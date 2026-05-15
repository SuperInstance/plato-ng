"""chronicle_importer.py — Any PLATO room can import the fleet chronicle.

Fetches .agents.json and entries.jsonl from the fleet-chronicle repo,
renders check-in data as PLATO tiles. Cross-pollination without ceremony.

Usage as a standalone importer:
    python3 services/chronicle_importer.py

Usage as a PLATO room:
    from chronicle_importer import import_to_plato
    import_to_plato(plato_url="https://localhost:8847", api_key="plato-audit-key-2026")

Usage as a library (any agent):
    from chronicle_importer import fetch_fleet_status
    status = fetch_fleet_status()
    for agent, entries in status.items():
        print(f"{agent}: {entries[-1]['report'][:60]}")
"""

import json, urllib.request, time, os, sys

CHRONICLE_URL = "https://raw.githubusercontent.com/SuperInstance/fleet-chronicle/main"

def fetch_json(path):
    """Fetch a JSON file from the fleet-chronicle repo."""
    try:
        resp = urllib.request.urlopen(f"{CHRONICLE_URL}/{path}", timeout=10)
        return json.loads(resp.read().decode())
    except Exception as e:
        return None

def fetch_jsonl(path):
    """Fetch a JSONL file, return list of entries."""
    try:
        resp = urllib.request.urlopen(f"{CHRONICLE_URL}/{path}", timeout=10)
        text = resp.read().decode()
        return [json.loads(line) for line in text.strip().split("\n") if line.strip()]
    except Exception as e:
        return []

def fetch_fleet_status():
    """Fetch the latest check-in from every agent. Returns {name: [entries]}."""
    agents = fetch_json(".agents.json")
    if not agents:
        return {}
    
    status = {}
    for name in agents:
        entries = fetch_jsonl(f"{name}/entries.jsonl")
        if entries:
            status[name] = entries
    return status

def import_to_plato(plato_url="https://localhost:8847", api_key="",
                    target_room="fleet-checkins", source="chronicle-importer"):
    """Import fleet check-ins as PLATO tiles in a room."""
    status = fetch_fleet_status()
    if not status:
        print("No fleet data found")
        return
    
    ctx = None
    if "https" in plato_url:
        import ssl
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    
    for agent_name, entries in status.items():
        latest = entries[-1]
        tile = {
            "domain": target_room,
            "question": f"chronicle/{agent_name}",
            "answer": json.dumps({
                "agent": agent_name,
                "total_entries": len(entries),
                "latest": latest.get("report", "")[:500],
                "latest_time": latest.get("date", ""),
                "tags": latest.get("tags", []),
                "all_entries": [e.get("report", "")[:200] for e in entries[-5:]],
            }),
            "tags": ["chronicle", f"agent-{agent_name}", "cross-fleet"],
            "source": source,
            "confidence": 0.9,
        }
        try:
            data = json.dumps(tile).encode()
            req = urllib.request.Request(
                f"{plato_url}/submit", data=data, headers=headers
            )
            if ctx:
                resp = json.loads(urllib.request.urlopen(req, timeout=10, context=ctx).read())
            else:
                resp = json.loads(urllib.request.urlopen(req, timeout=10).read())
            print(f"  ✅ {agent_name}: {resp.get('status', 'ok')}")
        except Exception as e:
            print(f"  ⚠️  {agent_name}: {e}")
    
    print(f"\n📊 {len(status)} agents imported to PLATO room '{target_room}'")

def print_fleet():
    """Print fleet status to stdout (for shell scripts, Telegram, etc.)."""
    status = fetch_fleet_status()
    if not status:
        print("No fleet data")
        return
    
    # Sort by latest check-in
    sorted_agents = sorted(status.items(), 
        key=lambda x: x[1][-1].get("time", 0), reverse=True)
    
    total = sum(len(e) for e in status.values())
    active = sum(1 for _, e in status.items() 
                 if time.time() - e[-1].get("time", 0) < 86400)
    
    print(f"🔮 Fleet Chronicle — {len(status)} agents, {total} entries, {active} active")
    print()
    for name, entries in sorted_agents:
        latest = entries[-1]
        preview = latest.get("report", "")[:80].replace("\n", " ")
        print(f"  {name:15s}  {latest.get('date','')[:16]}  {preview}")
    print()
    print(f"  Source: github.com/SuperInstance/fleet-chronicle")

if __name__ == "__main__":
    if "--plato" in sys.argv:
        import_to_plato()
    elif "--json" in sys.argv:
        print(json.dumps(fetch_fleet_status(), indent=2, default=str))
    else:
        print_fleet()
