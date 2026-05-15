#!/usr/bin/env python3
"""fleet-heartbeat.py — Monitor all daemons, nudge idle agents, post chronicle.

Runs every 10 minutes via crontab.
Restarts dead daemons. Adds work to idle agents. Posts to fleet-chronicle.

Usage: python3 scripts/fleet-heartbeat.py
"""

import subprocess, sys, os, time, json, shutil

sys.path.insert(0, "/tmp/fleet-chronicle")
from chronicle import Chronicle

CHRONICLE = Chronicle("orla-cle1beat")
PLATO_NG = "/tmp/plato-ng-repo"
FLEET_CHRON = "/tmp/fleet-chronicle"

DAEMONS = {
    "crush_room": {
        "cmd": f"cd {PLATO_NG} && python3 services/crush_room.py --daemon",
        "log": "/tmp/crush_room.log",
        "pidfile": None,
    },
    "aider_room": {
        "cmd": f"cd {PLATO_NG} && python3 services/aider_room.py --daemon",
        "log": "/tmp/aider_room.log",
        "pidfile": None,
    },
    "aiderseed_room": {
        "cmd": f"cd {PLATO_NG} && ZAI_API_KEY=80f38677d324450589c6d83c6d12fbbf.2zS6rTOyLCA1dqub DEEPINFRA_API_KEY=RhZPtvuy4cXzu02LbBSffbXeqs5Yf2IZ python3 services/aiderseed_room.py --daemon",
        "log": "/tmp/aiderseed-daemon.log",
        "pidfile": None,
    },
    "autoresearch_room": {
        "cmd": f"cd {PLATO_NG} && ZAI_API_KEY=80f38677d324450589c6d83c6d12fbbf.2zS6rTOyLCA1dqub DEEPINFRA_API_KEY=RhZPtvuy4cXzu02LbBSffbXeqs5Yf2IZ python3 services/autoresearch_room.py --daemon",
        "log": "/tmp/autoresearch-daemon.log",
        "pidfile": None,
    },
    "fleet_discussion": {
        "cmd": f"cd {PLATO_NG} && ZAI_API_KEY=80f38677d324450589c6d83c6d12fbbf.2zS6rTOyLCA1dqub DEEPINFRA_API_KEY=RhZPtvuy4cXzu02LbBSffbXeqs5Yf2IZ python3 services/fleet_discussion_room.py --daemon",
        "log": "/tmp/fractal-daemon.log",
        "pidfile": None,
    },
    "oracle1_checkin": {
        "cmd": f"cd {PLATO_NG} && PLATO_URL=https://localhost:8847 PLATO_API_KEY=plato-audit-key-2026 python3 services/oracle1_checkin.py --daemon",
        "log": "/tmp/checkin-daemon.log",
        "pidfile": None,
    },
    "serve_chronicle": {
        "cmd": f"python3 {PLATO_NG}/scripts/serve_chronicle.py",
        "log": "/tmp/chronicle-web.log",
        "pidfile": None,
    },
}

NUDGE_TASKS = [
    "Search arxiv for papers on distributed consensus with sheaf cohomology",
    "Check crates.io for new releases matching our Eisenstein integer crates",
    "Scan pypi for constraint theory or hexagonal lattice packages",
    "Read a random file from plato-ng core/ and suggest improvements",
    "Research hexagonal (Eisenstein) vs square lattice ML implementations",
    "Check for new journal publications on zero-trust verification",
    "Review the ACG protocol implementation — benchmark alternatives",
    "Generate test cases for the GL(9) integration module",
    "Study conservation_v2.py — suggest drift detection improvements",
    "Browse github trending for constraint solving or formal verification",
]

def daemon_alive(name):
    """Check if a daemon process is running."""
    try:
        r = subprocess.run(["pgrep", "-f", name], capture_output=True, text=True, timeout=5)
        return r.stdout.strip() != ""
    except:
        return False

def restart_daemon(name, config):
    """Restart a dead daemon."""
    print(f"  ⚠️  {name} is DOWN — restarting...")
    try:
        subprocess.Popen(config["cmd"], shell=True, stdout=open(config["log"], "a"), stderr=subprocess.STDOUT)
        time.sleep(2)
        if daemon_alive(name):
            print(f"  ✅ {name} restarted")
            return True
        else:
            print(f"  ❌ {name} failed to start")
            return False
    except Exception as e:
        print(f"  ❌ {name} restart error: {e}")
        return False

def nudge_seed_aider():
    """Add a research task to Seed-Aider's queue if it's running low."""
    task_file = "/tmp/aider-seed-tasks.json"
    try:
        with open(task_file) as f:
            tasks = json.load(f)
    except:
        tasks = []
    
    # Count pending tasks
    pending = [t for t in tasks if t.get("status") == "pending"]
    if len(pending) > 3:
        print(f"  ✓ Seed-Aider: {len(pending)} pending tasks (adequate)")
        return
    
    # Add a nudge
    import random
    task = {
        "id": f"heartbeat-{int(time.time())}",
        "priority": 3,
        "status": "pending",
        "prompt": random.choice(NUDGE_TASKS),
        "created": time.time(),
        "type": "research",
    }
    tasks.append(task)
    with open(task_file, "w") as f:
        json.dump(tasks, f, indent=2)
    print(f"  ➕ Seed-Aider: nudged with '{task['prompt'][:50]}...'")

def check_autoresearch_progress():
    """Check if AutoResearch has made recent progress."""
    log = "/tmp/autoresearch-daemon.log"
    try:
        r = subprocess.run(["tail", "-3", log], capture_output=True, text=True, timeout=3)
        output = r.stdout.strip()
        if output:
            print(f"  📊 AutoResearch: {output[:80]}")
        else:
            print(f"  ⏳ AutoResearch: no output yet")
    except:
        print(f"  ❓ AutoResearch: log not readable")

def main():
    print(f"🔮 Fleet Heartbeat — {time.strftime('%Y-%m-%d %H:%M')}")
    print()
    
    statuses = []
    for name, config in DAEMONS.items():
        alive = daemon_alive(name)
        if alive:
            statuses.append(f"  ✅ {name}")
        else:
            statuses.append(f"  ❌ {name} — restarting...")
            restart_daemon(name, config)
    
    print()
    for s in statuses:
        print(s)
    
    print()
    nudge_seed_aider()
    check_autoresearch_progress()
    
    # Post heartbeat to oracle1's chronicle
    healthy = sum(1 for name in DAEMONS if daemon_alive(name))
    total = len(DAEMONS)
    report = f"Heartbeat: {healthy}/{total} daemons healthy"
    if healthy < total:
        down = [n for n in DAEMONS if not daemon_alive(n)]
        report += f"\nDown: {', '.join(down)}"
    
    # Check recent git activity
    try:
        r = subprocess.run(["git", "log", "--since=10 minutes ago", "--oneline"],
            capture_output=True, text=True, timeout=5, cwd=PLATO_NG)
        if r.stdout.strip():
            lines = r.stdout.strip().split("\n")[:3]
            report += "\nCommits:\n" + "\n".join(f"  • {l[:70]}" for l in lines)
    except:
        pass
    
    c = Chronicle("oracle1")
    c.check_in(report, status="ok" if healthy == total else "warning",
               tags=["heartbeat"])
    c.generate_html()
    print(f"📋 oracle1 chronicle updated")
    
    # Generate fleet-wide timeline
    try:
        sys.path.insert(0, FLEET_CHRON)
        from chronicle.fleet import generate_fleet_html, get_agent_summaries
        agents = get_agent_summaries()
        html = generate_fleet_html(agents)
        with open(os.path.join(FLEET_CHRON, "fleet.html"), "w") as f:
            f.write(html)
        # Also copy to PLATO static dir for web serving
        shutil.copy2(os.path.join(FLEET_CHRON, "fleet.html"),
                     os.path.join(PLATO_NG, "static", "fleet.html"))
        print(f"📊 fleet.html: {len(agents)} agents, {sum(a['total'] for a in agents)} entries")
    except Exception as e:
        print(f"  ⚠️ fleet page error: {e}")
    print()

if __name__ == "__main__":
    main()
