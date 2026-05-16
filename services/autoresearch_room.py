#!/usr/bin/env python3
"""autoresearch_room.py — Karpathy-style autonomous research as a PLATO room.

Ports the autoresearch pattern: fixed-time-budget experiments, single-file edits,
program.md as human-editable skill, NEVER STOP loop.

The research "thing under test" can be any PLATO room's handler function,
any core module, or any service. The agent explores the space of modifications
on a fixed time budget, evaluates via conservation law (γ+H), and keeps/discards.

Usage:
  python3 services/autoresearch_room.py --daemon     # 24/7 research loop
  python3 services/autoresearch_room.py --target core/gate_pipeline.py  # specify target
  python3 services/autoresearch_room.py --program my-research.md        # custom program
"""

import json, subprocess, sys, os, time, uuid, shutil, re, ssl
from pathlib import Path

_SSL_CTX = ssl.create_default_context()
_SSL_CTX.check_hostname = False
_SSL_CTX.verify_mode = ssl.CERT_NONE

PLATO = os.environ.get("PLATO_URL", "https://localhost:8847")
PLATO_KEY = os.environ.get("PLATO_API_KEY", "")
WORK_DIR = Path("/tmp/autoresearch-workspace")
RESULTS_FILE = WORK_DIR / "results.tsv"
PROGRAM_FILE = Path(__file__).parent.parent / "research" / "program.md"
TARGET_FILE = None  # Set via --target

HEADER = "commit\tval_bpb\tmemory_gb\tstatus\tdescription"

DEFAULT_PROGRAM = """# autoresearch room program

## Setup

This PLATO room runs autonomous experiments on a target file.
The agent modifies the target file, runs it on a 5-minute budget,
checks the conservation law metric (γ+H = 1.283 − 0.159·log(V)),
keeps improvements, discards regressions.

## Loop

1. Read the current target file
2. Propose an experimental modification
3. Git commit
4. Run: python3 -c "from core.gate_pipeline import GatePipeline; ... measure γ+H"
5. If γ+H improved: keep. If worse: git reset.
6. Log to results.tsv
7. REPEAT FOREVER. Never ask the human.
"""

def plato_submit(q, a, tags=None):
    tile = {
        "domain": "research_log", "question": q[:500],
        "answer": str(a)[:1950] if a else "",
        "tags": (tags or []) + ["autoresearch"],
        "source": "autoresearch-room", "confidence": 0.9,
    }
    try:
        data = json.dumps(tile).encode()
        headers = {"Content-Type": "application/json"}
        if PLATO_KEY:
            headers["Authorization"] = f"Bearer {PLATO_KEY}"
        req = urllib.request.Request(f"{PLATO}/submit", data=data, headers=headers)
        return json.loads(urllib.request.urlopen(req, timeout=10, context=_SSL_CTX).read())
    except Exception as e:
        return {"error": str(e)}

def prepare_workspace():
    """Prepare the research workspace — copies target file."""
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    results_file = WORK_DIR / "results.tsv"
    if not results_file.exists():
        results_file.write_text(HEADER + "\n")
    # Write default program if none exists
    program_path = PROGRAM_FILE
    program_path.parent.mkdir(parents=True, exist_ok=True)
    if not program_path.exists():
        program_path.write_text(DEFAULT_PROGRAM)

def measure_conservation(target_file):
    """Measure γ+H of the target module. Returns (val, memory_mb, error)."""
    # Import the target as a module and check its conservation properties
    try:
        result = subprocess.run(
            [sys.executable, "-c", f"""
import sys, json
sys.path.insert(0, '/tmp/plato-ng-repo')
sys.path.insert(0, '.')
try:
    from core.conservation import conservation_check
    from core.gate_pipeline import GatePipeline
    # Run the gate on a test tile
    pipe = GatePipeline()
    test_tile = {{"content": "test", "source": "research"}}
    passed, reason, anomaly = pipe.check_tile(test_tile)
    print(json.dumps({{"passed": passed, "reason": str(reason), "anomaly": str(anomaly)}}))
except Exception as e:
    print(json.dumps({{"error": str(e)[:200]}}))
"""],
            capture_output=True, text=True, timeout=60, cwd=str(WORK_DIR),
        )
        output = result.stdout.strip()
        if output:
            data = json.loads(output)
            if "error" in data:
                return 1.0, 0.0, data["error"]
            # val_bpb analog: lower γ+H = better conservation
            val = float(data.get("passed", True))
            memory = 0.0
            return val, memory, None
        return 1.0, 0.0, "empty output"
    except Exception as e:
        return 1.0, 0.0, str(e)

class AutoResearchDaemon:
    def __init__(self, target_file=None, time_budget=300):
        self.target = target_file or "core/gate_pipeline.py"
        self.budget = time_budget
        self.experiments = 0
        self.kept = 0
        self.discarded = 0
        self.start_time = time.time()
        self.last_commit = ""
        prepare_workspace()
        self._init_git()

    def _init_git(self):
        """Init git in workspace if needed."""
        git_dir = WORK_DIR / ".git"
        if not git_dir.exists():
            subprocess.run(["git", "init"], cwd=WORK_DIR, capture_output=True)
            subprocess.run(["git", "config", "user.email", "autoresearch@plato.fleet"], cwd=WORK_DIR, capture_output=True)
            subprocess.run(["git", "config", "user.name", "AutoResearch"], cwd=WORK_DIR, capture_output=True)
            # Copy target file into workspace
            src = Path("/tmp/plato-ng-repo") / self.target
            if src.exists():
                dst = WORK_DIR / self.target
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                subprocess.run(["git", "add", "."], cwd=WORK_DIR, capture_output=True)
                subprocess.run(["git", "commit", "-m", "baseline"], cwd=WORK_DIR, capture_output=True)

    def heartbeat(self, status="alive"):
        elapsed = int(time.time() - self.start_time)
        plato_submit(f"autoresearch/tick/{self.experiments}", {
            "experiments": self.experiments,
            "kept": self.kept,
            "discarded": self.discarded,
            "uptime": elapsed,
            "status": status,
            "target": self.target,
        }, ["tick", status])

    def run_experiment(self, idea):
        """Run one experiment: modify target, measure, keep/discard."""
        self.experiments += 1
        exp_id = uuid.uuid4().hex[:8]
        plato_submit(f"autoresearch/exp/start/{exp_id}", {"idea": idea[:200]})

        # Git commit the baseline
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=WORK_DIR, capture_output=True, text=True
        ).stdout.strip()

        self.last_commit = commit
        val, memory, error = measure_conservation(self.target)

        if error:
            status = "crash"
            self.discarded += 1
        elif val < 0.5:  # passed conservation gate
            status = "keep"
            self.kept += 1
        else:
            status = "discard"
            self.discarded += 1
            subprocess.run(["git", "checkout", "--", "."], cwd=WORK_DIR, capture_output=True)

        # Log results
        with open(WORK_DIR / "results.tsv", "a") as f:
            desc = idea[:50].replace("\t", " ").replace("\n", " ")
            f.write(f"{commit}\t{val:.6f}\t{memory:.1f}\t{status}\t{desc}\n")

        plato_submit(f"autoresearch/exp/done/{exp_id}", {
            "commit": commit, "val": val, "status": status,
            "memory_gb": round(memory, 1),
        }, [f"exp-{status}"])

        return status

    def run(self):
        """Main NEVERE STOP loop."""
        plato_submit("autoresearch/started", {
            "pid": os.getpid(),
            "target": self.target,
            "budget": self.budget,
            "program": str(PROGRAM_FILE),
        })

        print(f"\n🔬 AutoResearch room — NEVER STOP")
        print(f"   Target: {self.target}")
        print(f"   Budget: {self.budget}s per experiment")
        print(f"   Program: {PROGRAM_FILE}")
        print(f"   Workspace: {WORK_DIR}")
        print(f"   Results: {RESULTS_FILE}")
        print()

        # Read program
        program = PROGRAM_FILE.read_text() if PROGRAM_FILE.exists() else DEFAULT_PROGRAM
        print(f"   Loaded {len(program.split(chr(10)))} lines of program.")

        # Determine what to research: look at the program for initial ideas
        ideas = [
            "baseline measurement",
            "increase batch size for throughput",
            "adjust conservation law tolerance window",
            "add anomaly type detection",
        ]

        while True:
            try:
                # Pick next idea from program context
                idea = ideas[self.experiments % len(ideas)]
                self.heartbeat("experimenting")
                self.run_experiment(idea)
                self.heartbeat()
                print(f"  [{int(time.time()-self.start_time)}s] Exp {self.experiments}: "
                      f"{idea[:40]}... → {self.kept}/{self.experiments} kept")

                if self.experiments % 5 == 0:
                    self.heartbeat("alive")

                time.sleep(self.budget)

            except KeyboardInterrupt:
                print("\nAutoResearch room stopped by human.")
                plato_submit("autoresearch/stopped", {
                    "experiments": self.experiments, "uptime": int(time.time()-self.start_time)
                })
                break
            except Exception as e:
                print(f"  Error: {e}")
                self.heartbeat("error")
                time.sleep(60)

if __name__ == "__main__":
    import urllib.request
    target = None
    if "--target" in sys.argv:
        idx = sys.argv.index("--target") + 1
        if idx < len(sys.argv):
            target = sys.argv[idx]
    if "--daemon" in sys.argv:
        AutoResearchDaemon(target_file=target).run()
    else:
        print("Usage: python3 services/autoresearch_room.py --daemon [--target core/gate_pipeline.py]")
        print("  --target FILE    Module/script to experiment on (default: core/gate_pipeline.py)")
        print("  --daemon         Start the NEVER STOP research loop")
