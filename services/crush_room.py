#!/usr/bin/env python3
"""PLATO Crush Room — Crush AI assistant as a PLATO Loop Room.

Submitting to this room is like talking to Crush. Results come back as PLATO tiles.

Usage:
  # Submit a task (agent or human)
  curl -X POST localhost:8847/submit \\
    -d '{"domain":"crush","question":"crush/task","answer":"analyze this code...","source":"any-agent"}'

  # Start the daemon (background tasks from queue)
  python3 services/crush_room.py --daemon

  # Single task
  python3 services/crush_room.py "analyze this function for bugs"
"""

import json, urllib.request, subprocess, sys, os, time, threading

PLATO = "http://localhost:8847"
ROOM = "crush"
CRUSH_BIN = "/home/ubuntu/.npm-global/bin/crush"

def submit(q, a, tags):
    """Submit a tile to PLATO."""
    tile = {"domain": "research_log", "question": q, "answer": str(a)[:1950],
            "tags": tags + ["crush-room"], "source": ROOM, "confidence": 0.9}
    try:
        d = json.dumps(tile).encode()
        req = urllib.request.Request(f"{PLATO}/submit", data=d, headers={"Content-Type":"application/json"})
        return json.loads(urllib.request.urlopen(req, timeout=10).read())
    except Exception as e:
        return {"error": str(e)}

def run_crush(prompt, context="", model=""):
    """Run Crush on a prompt with optional context. Returns output string."""
    cmd = [CRUSH_BIN, "run"]
    if model:
        cmd.extend(["--model", model])
    if context:
        # Pipe context through stdin
        proc = subprocess.run(cmd, input=context + "\n\n" + prompt,
                            capture_output=True, text=True, timeout=120)
    else:
        proc = subprocess.run(cmd + [prompt],
                            capture_output=True, text=True, timeout=120)
    
    output = proc.stdout.strip()
    if proc.stderr:
        output += f"\n[stderr: {proc.stderr[:200]}]"
    if not output:
        output = "[no output]"
    return output

def process_task(tile):
    """Process a single task tile with Crush. Returns result dict."""
    prompt = tile.get("answer", tile.get("question", ""))
    context = tile.get("context", "")
    model = tile.get("model", "")
    
    result = run_crush(prompt, context, model)
    
    return {
        "original_prompt": prompt[:100],
        "result": result[:1500],
        "result_length": len(result),
    }

# ── Daemon Mode ──

class CrushDaemon:
    """Daemon that polls the crush room for tasks and processes them."""
    
    def __init__(self, poll_interval=5):
        self.poll_interval = poll_interval
        self.processed = set()
    
    def poll(self):
        """Check for new task tiles."""
        try:
            resp = json.loads(urllib.request.urlopen(f"{PLATO}/room/research_log/history", timeout=10).read())
            tiles = resp.get("tiles", []) if isinstance(resp, dict) else resp
            tasks = [t for t in tiles 
                     if "crush/task" in t.get("question", "")
                     and t.get("_id", "") not in self.processed]
            
            for task in tasks:
                task_id = task.get("_id", id(task))
                self.processed.add(task_id)
                print(f"  Processing task: {task.get('question','')[:50]}...")
                
                result = process_task(task)
                submit(f"crush/result/{int(time.time())}", json.dumps(result),
                       ["crush-result", "task-complete"])
                print(f"  Done: {result['result_length']} chars")
        except Exception as e:
            print(f"  Poll error: {e}")
    
    def run(self):
        """Run the daemon loop."""
        print(f"Crush daemon polling every {self.poll_interval}s...")
        while True:
            self.poll()
            time.sleep(self.poll_interval)

# ── Register Room ──

submit("crush/room/description", json.dumps({
    "name": "Crush Room",
    "type": "Agentic Loop Room",
    "description": "Crush AI assistant embedded in PLATO. Submit tasks as tiles, get results back.",
    "usage": "POST a tile with crush/task question and your prompt as answer",
    "daemon": "python3 services/crush_room.py --daemon",
    "single": "python3 services/crush_room.py 'your prompt here'"
}), ["crush-room", "description", "registered"])

# ── CLI ──

if __name__ == "__main__":
    if "--daemon" in sys.argv:
        daemon = CrushDaemon(poll_interval=5)
        daemon.run()
    elif len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:])
        print(f"Running Crush: {prompt[:60]}...")
        result = run_crush(prompt)
        print(result[:1000])
    else:
        print("Crush Room — PLATO-native Crush assistant")
        print()
        print("  python3 services/crush_room.py --daemon")
        print("    Start daemon, polls for tasks every 5s")
        print()
        print("  python3 services/crush_room.py 'analyze this code'")
        print("    Single-shot Crush task")
        print()
        print("  Or submit to PLATO:")
        print("    curl -X POST localhost:8847/submit \\")
        print("      -d '{\"domain\":\"research_log\",\"question\":\"crush/task\",\"answer\":\"analyze X\"}'")
