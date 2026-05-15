#!/usr/bin/env python3
"""PLATO-NG launcher — starts all services."""
import subprocess, sys, os, time

SERVICES = {
    "mud": "services/mud_telnet.py",
    "bridge": "services/plato_mud_bridge.py",
    "daemon": "scripts/perpetual-daemon-v2.py",
}

def start(name, script):
    print(f"Starting {name}...")
    p = subprocess.Popen([sys.executable, script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    if p.poll() is None:
        print(f"  {name} running (PID {p.pid})")
    else:
        print(f"  {name} FAILED to start")
    return p

if __name__ == "__main__":
    print("PLATO-NG Launcher")
    print("=" * 40)
    processes = {}
    for name, script in SERVICES.items():
        if os.path.exists(script):
            processes[name] = start(name, script)
        else:
            print(f"  {name}: script not found")
    
    print(f"\n{len(processes)} services running")
    print("MUD: telnet localhost 7777")
    print("PLATO: curl localhost:8847")
    
    try:
        while True: time.sleep(60)
    except KeyboardInterrupt:
        for name, p in processes.items():
            p.terminate()
        print("\nAll services stopped.")
