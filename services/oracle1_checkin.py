#!/usr/bin/env python3
"""oracle1-checkin — PLATO chronicle daemon using the standalone oracle1-chronicle module.

This is a thin wrapper. The core logic lives at:
  https://github.com/SuperInstance/oracle1-chronicle

Usage:
  python3 services/oracle1_checkin.py --daemon     # 24/7 check-in loop
  python3 services/oracle1_checkin.py --now         # One check-in
  python3 services/oracle1_checkin.py --web         # Generate HTML chronicle
"""

import sys, os, time, json, subprocess

# Import from the fleet-chronicle module
FLEET_CHRONICLE = "/tmp/fleet-chronicle"
sys.path.insert(0, FLEET_CHRONICLE)
try:
    from chronicle import PlatoChronicle
except ImportError:
    print("ERROR: fleet-chronicle not found. Clone:")
    print(f"  git clone https://github.com/SuperInstance/fleet-chronicle.git {FLEET_CHRONICLE}")
    sys.exit(1)

PLATO_URL = os.environ.get("PLATO_URL", "https://localhost:8847")
PLATO_KEY = os.environ.get("PLATO_API_KEY", "plato-audit-key-2026")
CHECKIN_ROOM = "oracle1-checkin"

def compose_checkin():
    """Gather status and return (report_text, metadata_dict)."""
    pc = PlatoChronicle(PLATO_URL, CHECKIN_ROOM, PLATO_KEY)
    entries = pc.history(limit=1)

    # Gather daemon status
    daemon_lines = []
    daemon_count = 0
    try:
        r = subprocess.run(["ps", "aux"], capture_output=True, text=True, timeout=5)
        for line in r.stdout.split("\n"):
            if "_room" in line or "oracle1_checkin" in line:
                daemon_count += 1
                parts = line.split()
                pid = parts[1] if len(parts) > 1 else "?"
                cmd = parts[-1] if parts else "?"
                state = parts[7] if len(parts) > 7 else "?"
                daemon_lines.append(f"  PID {pid} [{state}] {cmd[:20]}")
    except:
        pass

    # Git changes in last 10 min
    changes = []
    try:
        r = subprocess.run(["git", "log", "--since=10 minutes ago", "--oneline"],
            capture_output=True, text=True, timeout=5,
            cwd="/tmp/plato-ng-repo")
        if r.stdout.strip():
            for line in r.stdout.strip().split("\n")[:5]:
                changes.append(f"  • {line[:70]}")
    except:
        pass

    # Build report
    report = f"DAEMONS: {daemon_count} running\n"
    for l in daemon_lines[:3]:
        report += l + "\n"
    if changes:
        report += "\nCHANGES:\n" + "\n".join(changes) + "\n"

    tags = ["checkin"]
    metadata = {
        "daemons": daemon_count,
        "changes": len(changes),
        "epoch": int(time.time()),
    }
    return report.strip(), tags, metadata


if __name__ == "__main__":
    pc = PlatoChronicle(PLATO_URL, CHECKIN_ROOM, PLATO_KEY)

    if "--daemon" in sys.argv:
        print(f"🔮 Oracle1 Chronicle — 10-minute loop")
        print(f"   Module: https://github.com/SuperInstance/oracle1-chronicle")
        print(f"   PLATO:  {PLATO_URL}/room/{CHECKIN_ROOM}/history")
        n = 0
        while True:
            n += 1
            report, tags, meta = compose_checkin()
            status = pc.report(report, tags=tags, metadata=meta)
            print(f"  #{n} — {time.strftime('%H:%M')} → {status}")
            if n % 288 == 0:
                pc.local.summarize()
            if n % 144 == 0:
                pc.local.generate_html()
            time.sleep(600)

    elif "--now" in sys.argv:
        report, tags, meta = compose_checkin()
        status = pc.report(report, tags=tags, metadata=meta)
        print(report)
        print(f"→ {status}")

    elif "--web" in sys.argv:
        path = pc.local.generate_html("/tmp/plato-ng-repo/static/checkin-chronicle.html")
        print(f"Chronicle: {path}")

    else:
        print("Oracle1 Chronicle — PLATO check-in daemon")
        print("  --daemon        Every 10 minutes")
        print("  --now           One check-in")
        print("  --web           Generate HTML chronicle")
        print()
        print(f"Module: https://github.com/SuperInstance/oracle1-chronicle")
        print(f"Room:   {PLATO_URL}/room/{CHECKIN_ROOM}/history")
