"""Shared PLATO client — single source of truth for tile operations.
All services and game rooms import from here instead of duplicating code.
"""

import json, urllib.request, time

PLATO_URL = "http://localhost:8847"

def submit(domain, question, answer, tags=None, source="plato-client", confidence=0.95):
    """Submit a tile to PLATO. Returns status dict."""
    answer_str = answer if isinstance(answer, str) else json.dumps(answer)
    tile = {
        "domain": domain,
        "question": question,
        "answer": answer_str[:1950],
        "tags": tags or [],
        "source": source,
        "confidence": confidence,
    }
    try:
        data = json.dumps(tile).encode()
        req = urllib.request.Request(
            f"{PLATO_URL}/submit", data=data,
            headers={"Content-Type": "application/json"}
        )
        resp = json.loads(urllib.request.urlopen(req, timeout=10).read())
        return resp.get("status", "?")
    except Exception as e:
        return f"err:{e}"

def read_room(room, limit=50):
    """Read tiles from a room. Returns list of tiles."""
    try:
        resp = json.loads(
            urllib.request.urlopen(f"{PLATO_URL}/room/{room}/history", timeout=10).read()
        )
        tiles = resp.get("tiles", []) if isinstance(resp, dict) else resp
        return tiles[-limit:]
    except:
        return []

def status():
    """Get PLATO server status."""
    try:
        resp = json.loads(
            urllib.request.urlopen(f"{PLATO_URL}/status", timeout=5).read()
        )
        return resp
    except:
        return {"status": "unreachable"}

def submit_result(room, result_dict, result_type, tags=None):
    """Submit a tournament/game result with standard format."""
    return submit(
        "research_log",
        f"{room}/{result_type}",
        json.dumps(result_dict),
        tags=tags,
        source=room.replace("/", "-"),
    )
