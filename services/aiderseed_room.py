#!/usr/bin/env python3
"""aiderseed_room.py — Perpetual Seed-2.0-mini Aider Room.

A fully autonomous PLATO room agent powered by DeepInfra Seed-2.0-mini.
Runs 24/7 on a task queue with low-priority background research.

Model: deepinfra/ByteDance/Seed-2.0-mini ($0.00003/1K tokens)
Cache optimization: consistent system prompts minimize real token spend

Usage:
  python3 services/aiderseed_room.py --daemon        # 24/7 task processor
  python3 services/aiderseed_room.py --research      # Low-priority research mode only
  python3 services/aiderseed_room.py 'task text'     # Single shot

API key: reads DEEPINFRA_API_KEY from env — NEVER hardcoded.
"""

import json, urllib.request, subprocess, sys, os, time, uuid, textwrap, random, ssl

_SSL_CTX = ssl.create_default_context()
_SSL_CTX.check_hostname = False
_SSL_CTX.verify_mode = ssl.CERT_NONE

PLATO = "https://localhost:8847"
AIDER = "/home/ubuntu/.local/bin/aider"
WORK_DIR = "/tmp/aider-seed-workspace"
TASK_FILE = "/tmp/aider-seed-tasks.json"     # Task queue persisted to disk
DONE_FILE = "/tmp/aider-seed-done.json"      # Completed tasks log

# ── Cache-optimized system prompt ──────────────────────────────────
# This prefix is identical every invocation → maximal aider cache hits
SYSTEM_PROMPT = textwrap.dedent("""\
You are Seed-Aider, an autonomous AI coding assistant running on Seed-2.0-mini.
You are CHEAP ($0.00003/K tokens) and ALWAYS ON. There is ALWAYS work to do.

Your task priorities:
  P0: DIRECT COMMANDS from the orchestrator (do these FIRST)
  P1: CODE TASKS from the task queue (implement features, fix bugs)
  P2: RESEARCH: trending papers, new crates.io/pypi packages, arxiv
  P3: EXPLORE: read random fleet repos, suggest improvements
  P4: IDLE: read documentation, generate tests, refactor

Response format:
  TASK: [task ID]
  STATUS: [working/done/blocked]
  RESULT: [what you found or built]
  NEXT: [what you recommend doing next]
""").strip()

# ── Low-priority research tasks ────────────────────────────────────
RESEARCH_TOPICS = [
    "Search arxiv for papers on distributed consensus, zero-trust verification",
    "Check crates.io for new CRDT libraries that match our constraint-crdt architecture",
    "Scan pypi for new agent frameworks or PLATO-like room architectures",
    "Read our flux-isa repo — suggest optimizations to the 256-opcode spec",
    "Compare pythagorean48 encoding against similar work in error-correcting codes",
    "Search for recent papers on sheaf cohomology in distributed systems",
    "Check github trending for constraint solving or formal verification repos",
    "Review constraint-theory-papers — identify the most publish-worthy result",
    "Scan SuperInstance fleet repos for code quality issues or bugs",
    "Research Eisenstein integer applications in signal processing (BPSK)",
    "Read a random file from plato-ng and suggest improvements",
    "Generate test cases for the conservation law gate pipeline",
    "Look at our acg_protocol implementation — benchmark against similar tools",
    "Search for hexagonal lattice ML implementations for comparison with ours",
    "Check for updates to our fleet-math-c dependencies",
]

def load_tasks():
    """Load task queue from disk."""
    try:
        with open(TASK_FILE) as f:
            tasks = json.load(f)
            # Ensure all tasks have required fields
            for t in tasks:
                t.setdefault("priority", 3)
                t.setdefault("status", "pending")
                t.setdefault("created", time.time())
            return tasks
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_tasks(tasks):
    """Save task queue to disk."""
    os.makedirs(os.path.dirname(TASK_FILE), exist_ok=True)
    # Keep only pending + in_progress
    keep = [t for t in tasks if t.get("status") in ("pending", "in_progress") or t.get("priority", 3) <= 2]
    with open(TASK_FILE, "w") as f:
        json.dump(keep, f, indent=2, default=str)

def log_done(task, result):
    """Log completed task."""
    os.makedirs(os.path.dirname(DONE_FILE), exist_ok=True)
    try:
        with open(DONE_FILE) as f:
            done = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        done = []
    done.append({
        "task": task,
        "result": result[:200] if result else "",
        "completed": time.time(),
    })
    # Keep last 100 done tasks
    with open(DONE_FILE, "w") as f:
        json.dump(done[-100:], f, indent=2, default=str)

def get_research_task():
    """Generate a low-priority research task."""
    return {
        "id": f"research-{uuid.uuid4().hex[:8]}",
        "priority": 4,
        "status": "pending",
        "prompt": random.choice(RESEARCH_TOPICS),
        "created": time.time(),
        "type": "research",
    }

def get_next_task(tasks):
    """Get highest-priority pending task, or generate a research task."""
    pending = [t for t in tasks if t.get("status") == "pending"]
    if pending:
        # Sort by priority (lower = higher), then by created time
        pending.sort(key=lambda t: (t.get("priority", 4), t.get("created", 0)))
        return pending[0]
    # Nothing pending — generate a research task
    research = get_research_task()
    tasks.append(research)
    save_tasks(tasks)
    return research

# ── PLATO helpers ──────────────────────────────────────────────────
def plato_submit(q, a, tags=None):
    """Submit a tile to PLATO."""
    if tags is None:
        tags = []
    tile = {
        "domain": "research_log",
        "question": q[:500],
        "answer": str(a)[:1950] if a else "",
        "tags": tags + ["aiderseed", "seed-room"],
        "source": "aiderseed",
        "confidence": 0.9,
    }
    try:
        data = json.dumps(tile).encode()
        req = urllib.request.Request(
            f"{PLATO}/submit",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        return json.loads(urllib.request.urlopen(req, timeout=10, context=_SSL_CTX).read())
    except Exception as e:
        print(f"PLATO submit error: {e}")
        return {}

def plato_history(room="research_log"):
    """Fetch room history."""
    try:
        r = json.loads(
            urllib.request.urlopen(f"{PLATO}/room/{room}/history", timeout=10, context=_SSL_CTX).read()
        )
        tiles = r.get("tiles", []) if isinstance(r, dict) else r
        return tiles
    except Exception as e:
        print(f"PLATO history error: {e}")
        return []

# ── Aider execution ────────────────────────────────────────────────
def run_aider(prompt, model="deepinfra/ByteDance/Seed-2.0-mini"):
    """Run aider with Seed mini model. Returns (output, error)."""
    os.makedirs(WORK_DIR, exist_ok=True)

    # Build the full prompt with cache-optimized system context
    full_prompt = f"{SYSTEM_PROMPT}\n\nTASK: {prompt}"

    cmd = [
        AIDER,
        "--model", model,
        "--no-git",
        "--yes",
        "--message", full_prompt,
        "--cache-prompts",           # Maximize cache hits
        "--no-suggest-shell-commands",
    ]

    # Set API key from env — NEVER hardcoded
    env = os.environ.copy()
    if "DEEPINFRA_API_KEY" in env:
        env["DEEPINFRA_API_KEY"] = env["DEEPINFRA_API_KEY"]

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,             # 5 min per task
            cwd=WORK_DIR,
            env=env,
        )
        return proc.stdout.strip()[:3000], proc.stderr.strip()[:1000]
    except subprocess.TimeoutExpired:
        return "", "TIMEOUT: Seed-aider task exceeded 300s"
    except Exception as e:
        return "", f"ERROR: {e}"

# ── Research mode ──────────────────────────────────────────────────
def do_research():
    """Run one research task and submit result to PLATO."""
    tasks = load_tasks()
    task = get_next_task(tasks)
    task["status"] = "in_progress"
    save_tasks(tasks)

    prompt = task.get("prompt", "Scan for new research")
    print(f"  Research: {prompt[:60]}...")

    plato_submit(
        f"aiderseed/research/start/{task['id']}",
        {"task": task["id"], "prompt": prompt},
        ["research", "seed"],
    )

    out, err = run_aider(prompt)

    result = out if out else err
    plato_submit(
        f"aiderseed/research/done/{task['id']}",
        {
            "task": task["id"],
            "prompt": prompt,
            "result": result[:1500],
            "error": err[:500] if err else "",
        },
        ["research", "seed", "done" if out else "fail"],
    )

    log_done(prompt, result)
    task["status"] = "done"
    save_tasks(tasks)
    return result

# ── Daemon ─────────────────────────────────────────────────────────
class SeedAiderDaemon:
    """Aider-Seed room daemon. Runs forever, processing tasks."""

    def __init__(self, interval=30, research_every=3):
        self.interval = interval           # Seconds between task checks
        self.research_every = research_every  # Every N ticks, do research
        self.tick_count = 0
        self.task_count = 0
        self.start_time = time.time()

    def heartbeat(self, status="alive", detail=""):
        """Submit a heartbeat tile to PLATO."""
        self.tick_count += 1
        plato_submit(
            f"aiderseed/tick/{self.tick_count}",
            {
                "tick": self.tick_count,
                "tasks_done": self.task_count,
                "uptime_sec": int(time.time() - self.start_time),
                "status": status,
                "detail": detail[:100],
            },
            ["heartbeat", f"tick-{self.tick_count}"],
        )

    def process_external_tasks(self):
        """Check PLATO for externally-submitted tasks."""
        tiles = plato_history()
        for t in tiles:
            q = t.get("question", "")
            if "aiderseed/task" in q or ("seed" in str(t.get("tags", [])) and "task" in q):
                # External task submission
                prompt = t.get("answer", "") or t.get("question", "")
                task = {
                    "id": f"ext-{uuid.uuid4().hex[:8]}",
                    "priority": 0,           # External = highest priority
                    "status": "pending",
                    "prompt": prompt,
                    "created": time.time(),
                    "type": "external",
                }
                tasks = load_tasks()
                tasks.insert(0, task)        # Top of queue
                save_tasks(tasks)
                print(f"  External task queued: {prompt[:50]}...")

    def run(self):
        """Main daemon loop."""
        plato_submit("aiderseed/started", {
            "pid": os.getpid(),
            "model": "deepinfra/ByteDance/Seed-2.0-mini",
            "interval": self.interval,
        }, ["seed-start"])

        print(f"\n🔮 Seed-Aider daemon started")
        print(f"   Model:    Seed-2.0-mini ($0.00003/1K tokens)")
        print(f"   Interval: {self.interval}s between tasks")
        print(f"   Research: every {self.research_every} ticks")
        print(f"   PID:      {os.getpid()}")
        print()

        while True:
            try:
                # Check for external tasks
                if self.tick_count % 3 == 0:
                    self.process_external_tasks()

                # Get next task
                tasks = load_tasks()
                task = get_next_task(tasks)

                if task.get("type") == "research":
                    # Research mode — run in background
                    self.heartbeat("researching")
                    result = do_research()
                    self.task_count += 1
                    self.heartbeat("done", result[:60])
                else:
                    # Priority task — run now
                    prompt = task.get("prompt", "")
                    print(f"  Task [{task.get('id','?')[:8]}]: {prompt[:60]}...")
                    self.heartbeat("working", task.get("id", "")[:8])

                    task["status"] = "in_progress"
                    save_tasks(tasks)

                    out, err = run_aider(prompt)

                    if out:
                        plato_submit(
                            f"aiderseed/done/{task.get('id','?')}",
                            {"result": out[:1500], "error": err[:500] if err else ""},
                            ["seed-done"],
                        )
                        self.task_count += 1
                        log_done(prompt, out)
                    else:
                        plato_submit(
                            f"aiderseed/fail/{task.get('id','?')}",
                            {"error": err[:500]},
                            ["seed-fail"],
                        )
                        log_done(prompt, f"FAILED: {err[:200]}")

                    task["status"] = "done"
                    save_tasks(tasks)
                    self.heartbeat("ready")

                # Heartbeat summary every 10 ticks
                if self.tick_count % 10 == 0:
                    uptime = int(time.time() - self.start_time)
                    print(f"  [{uptime}s] {self.task_count} tasks, {self.tick_count} ticks")
                    self.heartbeat("alive", f"{self.task_count} tasks done")

                # Adaptive interval: slower at night, faster if tasks queue grows
                hour = time.gmtime().tm_hour
                base_interval = self.interval
                if hour < 8 or hour > 22:  # Night mode
                    base_interval = min(base_interval * 2, 120)

                tasks = load_tasks()
                pending_count = len([t for t in tasks if t.get("status") == "pending"])
                if pending_count > 5:
                    base_interval = max(base_interval // 2, 10)  # Speed up if backlog

                time.sleep(base_interval)

            except KeyboardInterrupt:
                print("\nSeed-Aider daemon stopped.")
                plato_submit("aiderseed/stopped", {"uptime": int(time.time() - self.start_time)}, ["seed-stop"])
                break
            except Exception as e:
                print(f"  Error: {e}")
                self.heartbeat("error", str(e)[:60])
                time.sleep(self.interval)

# ── Main ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    if "--daemon" in sys.argv:
        # Start with research tasks pre-loaded
        tasks = load_tasks()
        if not tasks:
            # Seed initial task queue with research topics
            tasks = [get_research_task() for _ in range(min(5, len(RESEARCH_TOPICS)))]
            for t in tasks:
                t["status"] = "pending"
            save_tasks(tasks)
        SeedAiderDaemon().run()
    elif "--research" in sys.argv:
        do_research()
    elif "--add-task" in sys.argv:
        # Add a task: python3 services/aiderseed_room.py --add-task "do X"
        idx = sys.argv.index("--add-task") + 1
        if idx < len(sys.argv):
            prompt = " ".join(sys.argv[idx:])
            tasks = load_tasks()
            tasks.append({
                "id": f"manual-{uuid.uuid4().hex[:8]}",
                "priority": 1,
                "status": "pending",
                "prompt": prompt,
                "created": time.time(),
                "type": "manual",
            })
            save_tasks(tasks)
            print(f"Task added: {prompt[:60]}...")
        else:
            print("Usage: --add-task 'task description'")
    elif len(sys.argv) > 1:
        out, err = run_aider(" ".join(sys.argv[1:]))
        print(err if err else out[:2000])
    else:
        print("Seed-Aider Room — Perpetual Seed-2.0-mini coding assistant")
        print()
        print("Commands:")
        print("  --daemon              Start 24/7 task processor")
        print("  --research            Run one research task")
        print("  --add-task 'desc'     Add a task to the queue")
        print("  'task description'    Single-shot (no daemon)")
        print()
        print(f"Task queue: {TASK_FILE}")
        print(f"Done log:    {DONE_FILE}")
        print(f"Workspace:   {WORK_DIR}")
        print(f"Model:       deepinfra/ByteDance/Seed-2.0-mini")
        print(f"Cost:        ~$0.00003/1K tokens")
        print(f"API key:     $DEEPINFRA_API_KEY (env var — NEVER hardcoded)")
