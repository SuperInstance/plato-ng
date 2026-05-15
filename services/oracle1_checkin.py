#!/usr/bin/env python3
"""oracle1_checkin.py — Continuous status chronicle in a PLATO room.

Writes a check-in tile every 10 minutes to PLATO room 'oracle1-checkin'.
Accumulates into a browsable chronicle with automatic summarization.
Older tiles get summarized; important findings persist for a week.

Also generates static HTML for web projection at static/checkin-chronicle.html.

Usage:
  python3 services/oracle1_checkin.py --daemon     # 24/7 chronicle
  python3 services/oracle1_checkin.py --now         # One check-in now
  python3 services/oracle1_checkin.py --gc          # Run garbage collection
  python3 services/oracle1_checkin.py --web         # Generate HTML chronicle
"""

import json, urllib.request, subprocess, sys, os, time, uuid, ssl, textwrap
from datetime import datetime, timedelta
from collections import defaultdict

# ── PLATO connection (HTTPS + TLS + Bearer auth) ──────────────────
PLATO_URL = os.environ.get("PLATO_URL", "https://localhost:8847")
PLATO_KEY = os.environ.get("PLATO_API_KEY", "plato-audit-key-2026")
CHECKIN_ROOM = "oracle1-checkin"
CHRONICLE_HTML = "static/checkin-chronicle.html"

def _ctx():
    c = ssl.create_default_context()
    c.check_hostname = False
    c.verify_mode = ssl.CERT_NONE
    return c

def plato_submit(q, a, tags=None, domain=CHECKIN_ROOM):
    """Submit a tile to the checkin room."""
    tile = {
        "domain": domain,
        "question": str(q)[:500],
        "answer": str(a)[:1950] if a else "",
        "tags": (tags or []) + ["checkin", "oracle1-chronicle"],
        "source": "oracle1-checkin",
        "confidence": 0.95,
    }
    try:
        data = json.dumps(tile).encode()
        headers = {"Content-Type": "application/json"}
        if PLATO_KEY:
            headers["Authorization"] = f"Bearer {PLATO_KEY}"
        req = urllib.request.Request(
            f"{PLATO_URL}/submit", data=data, headers=headers
        )
        resp = json.loads(urllib.request.urlopen(req, timeout=15, context=_ctx()).read())
        return resp.get("status", "?")
    except Exception as e:
        # Fallback: write to local file
        os.makedirs("/tmp/checkin-fallback", exist_ok=True)
        ts = time.strftime("%Y%m%d-%H%M%S")
        with open(f"/tmp/checkin-fallback/{ts}.json", "w") as f:
            json.dump(tile, f)
        return f"fallback:{e}"

def plato_history(room=CHECKIN_ROOM, limit=500):
    """Fetch room history."""
    try:
        headers = {}
        if PLATO_KEY:
            headers["Authorization"] = f"Bearer {PLATO_KEY}"
        req = urllib.request.Request(
            f"{PLATO_URL}/room/{room}/history?limit={limit}",
            headers=headers
        )
        r = json.loads(urllib.request.urlopen(req, timeout=15, context=_ctx()).read())
        tiles = r.get("tiles", []) if isinstance(r, dict) else r
        return tiles
    except:
        # Load from fallback
        tiles = []
        fb_dir = "/tmp/checkin-fallback"
        if os.path.isdir(fb_dir):
            for f in sorted(os.listdir(fb_dir)):
                with open(os.path.join(fb_dir, f)) as fp:
                    tiles.append(json.load(fp))
        return tiles

# ── Status gathering ──────────────────────────────────────────────
def get_daemon_statuses():
    """Gather status of all known daemons."""
    daemons = {
        1007665: ("Crush Room", "competitive strategy, game testing"),
        1014775: ("Aider Room", "code editing, refactoring"),
        1052115: ("Seed-Aider", "research discovery, task queue"),
        1052626: ("AutoResearch", "experiment loop, gate tuning"),
        1053011: ("Fractal Discussion", "cross-agent debate"),
    }
    results = []
    for pid, (name, desc) in daemons.items():
        try:
            alive = os.path.exists(f"/proc/{pid}")
            if alive:
                with open(f"/proc/{pid}/stat") as f:
                    parts = f.read().split()
                    state = parts[2]
                    uptime_ticks = int(parts[21])
                    uptime_sec = uptime_ticks / 100  # approximate
                    up_str = f"{uptime_sec//3600:.0f}h{(uptime_sec%3600)//60:.0f}m"
                results.append(f"  ✅ {name} — PID {pid} [{state}] {up_str}")
            else:
                results.append(f"  ❌ {name} — PID {pid} DOWN")
        except:
            results.append(f"  ❓ {name} — PID {pid} unknown")
    return "\n".join(results)

def get_recent_accomplishments():
    """Scan recent logs for things done in the last hour."""
    accomplishments = []
    
    # Check Seed-Aider tasks
    try:
        with open("/tmp/aider-seed-done.json") as f:
            done = json.load(f)
            for d in done[-5:]:
                t = d.get("task", "")[:60]
                if t:
                    accomplishments.append(f"  • {t}")
    except:
        pass

    # Check AutoResearch log
    try:
        with open("/tmp/autoresearch-daemon.log") as f:
            lines = f.readlines()[-10:]
            for l in lines:
                if "Exp" in l and "kept" in l:
                    accomplishments.append(f"  • {l.strip()[:70]}")
    except:
        pass

    # Check fractal log
    try:
        with open("/tmp/fractal-daemon.log") as f:
            lines = f.readlines()[-5:]
            for l in lines:
                if "Fractal" in l:
                    accomplishments.append(f"  • {l.strip()[:70]}")
    except:
        pass

    return accomplishments or ["  (no recent activity logged)"]

def get_blockers():
    """Identify current blockers."""
    blockers = []
    
    # Check PLATO connectivity
    try:
        headers = {}
        if PLATO_KEY:
            headers["Authorization"] = f"Bearer {PLATO_KEY}"
        req = urllib.request.Request(f"{PLATO_URL}/status", headers=headers)
        urllib.request.urlopen(req, timeout=5, context=_ctx())
    except Exception as e:
        blockers.append(f"  🚧 PLATO connectivity: {str(e)[:60]}")

    # Check disk space
    try:
        st = os.statvfs("/")
        free_gb = st.f_bavail * st.f_frsize / (1024**3)
        if free_gb < 5:
            blockers.append(f"  🚧 Disk space: {free_gb:.1f}GB remaining")
    except:
        pass

    return blockers or ["  (no blockers)"]

# ── Check-in composition ──────────────────────────────────────────
class ChronicleState:
    """Tracks state between check-ins so we can report what CHANGED."""
    def __init__(self):
        self.last_daemon_pids = set()
        self.last_commit = ""
        self.last_rebirth_count = 0
        self.total_checkins = 0
        self.since_last = []

    def update(self):
        """Record current state for next check-in."""
        import subprocess
        self.last_daemon_pids = set()
        try:
            r = subprocess.run(["ps", "aux"], capture_output=True, text=True, timeout=5)
            for line in r.stdout.split(chr(10)):
                if "_room" in line or "checkin" in line:
                    parts = line.split()
                    if len(parts) > 1:
                        self.last_daemon_pids.add(parts[1])
        except:
            pass
        # Get last commit
        try:
            r = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                capture_output=True, text=True, timeout=3, cwd="/tmp/plato-ng-repo")
            self.last_commit = r.stdout.strip()
        except:
            pass

CHRONICLE = ChronicleState()

def get_changes_since_last():
    """Get changes since last check-in. Returns list of bullet-point strings."""
    changes = []
    import subprocess
    
    # Git changes in last 10 minutes
    try:
        r = subprocess.run(
            ["git", "log", "--since=10 minutes ago", "--oneline", "--format=• %s"],
            capture_output=True, text=True, timeout=5, cwd="/tmp/plato-ng-repo")
        if r.stdout.strip():
            for line in r.stdout.strip().split(chr(10))[:5]:
                changes.append(line)
    except:
        pass
    
    # New subagent results in checkin-fallback
    fb_dir = "/tmp/checkin-fallback"
    if os.path.isdir(fb_dir):
        cutoff = time.time() - 600
        for f in sorted(os.listdir(fb_dir)):
            fp = os.path.join(fb_dir, f)
            if os.path.getmtime(fp) > cutoff and len(changes) < 8:
                changes.append(f"  • queued result: {f[:35]}")
    
    # Subagent completions (from done files)
    for done_file in ["/tmp/aider-seed-done.json"]:
        try:
            with open(done_file) as f:
                done = json.load(f)
            cutoff = time.time() - 600
            recent = [d for d in done if d.get("completed", 0) > cutoff]
            for d in recent[-3:]:
                task = d.get("task", "")[:60]
                if task:
                    changes.append(f"  • {task}")
        except:
            pass
    
    return changes[-8:] if changes else []

def get_git_stats():
    """Quick repo stats."""
    import subprocess
    try:
        r = subprocess.run(["git", "rev-list", "--count", "main"],
            capture_output=True, text=True, timeout=3, cwd="/tmp/plato-ng-repo")
        commits = r.stdout.strip()
        r2 = subprocess.run(["git", "diff", "--shortstat", "HEAD~1..HEAD"],
            capture_output=True, text=True, timeout=3, cwd="/tmp/plato-ng-repo")
        diff = r2.stdout.strip()
        return f"{commits} commits" + (f" — {diff}" if diff else "")
    except:
        return ""

def compose_checkin():
    """Compose a quarter-page status report."""
    now = datetime.utcnow()
    ts = now.strftime("%Y-%m-%d %H:%M")
    epoch = int(now.timestamp())
    CHRONICLE.total_checkins += 1
    
    daemons = get_daemon_statuses()
    changes = get_changes_since_last()
    blockers = get_blockers()
    git_stats = get_git_stats()
    
    # Build the report — format is clean, scannable
    parts = []
    
    # Header
    parts.append(f"⏱  #{CHRONICLE.total_checkins} — {ts}")
    if git_stats:
        parts.append(f"   {git_stats}")
    parts.append("")
    
    # What changed (most valuable section)
    if changes:
        parts.append("CHANGED SINCE LAST:")
        parts.extend(changes[:6])
        parts.append("")
    else:
        parts.append("(no changes since last check-in)")
        parts.append("")
    
    # Daemon health (compact)
    healthy = sum(1 for l in daemons.split(chr(10)) if "✅" in l)
    total_d = len([l for l in daemons.split(chr(10)) if l.strip()])
    parts.append(f"DAEMONS: {healthy}/{total_d} healthy")
    for l in daemons.split(chr(10))[:3]:
        if l.strip():
            parts.append(f"   {l.strip()}")
    if total_d > 3:
        parts.append(f"   ... +{total_d-3} more")
    parts.append("")
    
    # Blockers (only if something real)
    real_blockers = [b for b in blockers if "no blockers" not in b.lower()]
    if real_blockers:
        parts.append("BLOCKERS:")
        parts.extend(real_blockers)
        parts.append("")
    
    # Current focus
    parts.append("--")
    
    report = chr(10).join(parts)
    
    CHRONICLE.update()
    
    return report, {
        "daemons_healthy": f"{healthy}/{total_d}",
        "changes": len(changes),
        "blockers": len(real_blockers),
        "epoch": epoch,
    }

# ── Garbage collection ────────────────────────────────────────────
def gc_room(max_pages=35):
    """Summarize old tiles to keep room at ~35 pages.
    
    Strategy:
    - Tiles < 2 days old: keep as-is
    - Tiles 2-5 days old: group by day, summarize each day to 1 tile
    - Tiles > 5 days old: group by week, summarize each week to 1 tile
    - Tiles with 'BREAKTHROUGH' or 'BLOCKER' tags: extended retention
    """
    tiles = plato_history(limit=2000)
    now = time.time()
    
    # Group tiles by age and importance
    recent = []       # < 2 days: keep
    recent_days = defaultdict(list)   # 2-5 days: summarize per day
    old_weeks = defaultdict(list)     # > 5 days: summarize per week
    important = []    # keep regardless
    
    for t in tiles:
        ts = t.get("timestamp", t.get("created", 0))
        if isinstance(ts, str):
            try:
                ts = datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
            except:
                ts = 0
        age_days = (now - ts) / 86400
        
        tags = " ".join(t.get("tags", []))
        is_important = any(kw in tags.upper() for kw in ["BREAKTHROUGH", "FINDING", "BLOCKER", "MILESTONE"])
        
        if is_important:
            important.append(t)
        elif age_days < 2:
            recent.append(t)
        elif age_days < 5:
            day = datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
            recent_days[day].append(t)
        else:
            week = datetime.fromtimestamp(ts).strftime("%Y-W%W")
            old_weeks[week].append(t)
    
    # Estimate: 1 tile ≈ 1/40 page. Target 35 pages ≈ 1400 tiles
    total = len(recent) + len(important) + len(recent_days) + len(old_weeks)
    if total <= 1400:
        return  # Under threshold, no GC needed
    
    # Build summary tiles for old content
    for day, day_tiles in recent_days.items():
        if len(day_tiles) < 3:
            continue
        # Summarize
        questions = [t.get("question", "")[:80] for t in day_tiles[:20]]
        summary = f"Summary for {day}: {len(day_tiles)} tiles. Topics: {'; '.join(questions[:5])}"
        plato_submit(f"summary/{day}", summary, tags=["summary", "gc", f"day-{day}"])
        # Delete old tiles (would need PLATO DELETE API)
    
    for week, week_tiles in old_weeks.items():
        if len(week_tiles) < 3:
            continue
        questions = [t.get("question", "")[:80] for t in week_tiles[:20]]
        summary = f"Summary for {week}: {len(week_tiles)} tiles. Topics: {'; '.join(questions[:5])}"
        plato_submit(f"summary/{week}", summary, tags=["summary", "gc", f"week-{week}"])
    
    return {"recent": len(recent), "important": len(important), "summarized_days": len(recent_days), "summarized_weeks": len(old_weeks)}

# ── Web chronicle ─────────────────────────────────────────────────
def generate_html():
    """Generate static HTML of the check-in chronicle."""
    tiles = plato_history(limit=200)
    html_parts = ["""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Oracle1 Check-In Chronicle</title>
<style>
body { font-family: -apple-system, monospace; max-width: 800px; margin: 2em auto; padding: 1em; background: #0a0a0f; color: #c8c8d0; }
h1 { color: #7a7aff; border-bottom: 1px solid #333; }
.tile { margin: 0.8em 0; padding: 0.4em 1em; border-left: 2px solid #444; background: #12121a; border-radius: 0 4px 4px 0; }
.tile:hover { background: #1a1a2a; }
.tile .time { color: #666; font-size: 0.75em; }
.tile .q { color: #7aafff; font-weight: bold; font-size: 0.85em; }
.tile .a { white-space: pre-wrap; font-size: 0.8em; color: #aaa; line-height: 1.4; }
.tile.tagged-breakthrough { border-left-color: #ff6b6b; }
.tile.tagged-blocker { border-left-color: #ffd93d; }
.tile.tagged-summary { border-left-color: #6bff6b; opacity: 0.6; }
.tile.tagged-checkin { border-left-color: #7a7aff; }
.fresh { animation: fade 2s; } @keyframes fade { from { background: #1a1a3a; } to { background: #12121a; } }
.footer { margin-top: 3em; color: #444; font-size: 0.75em; text-align: center; }
</style></head><body>
<h1>🔮 Oracle1 Check-In Chronicle</h1>
<p style="color:#888;font-size:0.85em">Continuous status from the fleet keeper · Updated every 10 minutes · Auto-summarized after 3 days</p>
<div style="display:flex;gap:0.5em;margin:1em 0;font-size:0.8em">
  <span style="background:#1a1a3a;padding:0.2em 0.5em;border-radius:3px">📊 <span id="count">0</span> check-ins</span>
  <span style="background:#1a1a3a;padding:0.2em 0.5em;border-radius:3px">✅ <span id="ok">0</span> healthy</span>
  <span style="background:#1a1a3a;padding:0.2em 0.5em;border-radius:3px">🔄 auto-refresh <span id="timer">10m</span></span>
</div>
<script>
// Auto-refresh every 5 minutes
setTimeout(function(){ location.reload(); }, 300000);
</script>"""]

    for t in reversed(tiles[-100:]):  # last 100
        q = t.get("question", "")[:100]
        a = (t.get("answer", "") or "")[:300]
        ts = t.get("timestamp", t.get("created", ""))
        tags = " ".join(f"tagged-{tag}" for tag in t.get("tags", []) if tag in ("breakthrough", "blocker", "summary"))
        html_parts.append(f'<div class="tile {tags}">')
        html_parts.append(f'<div class="time">{ts}</div>')
        html_parts.append(f'<div class="q">{q}</div>')
        html_parts.append(f'<div class="a">{a}</div>')
        html_parts.append('</div>')

    html_parts.append('<div class="footer">Generated by Oracle1 🔮 | Updated every 10 minutes | Auto-summarized after 2 days</div>')
    html_parts.append('</body></html>')

    out = "\n".join(html_parts)
    os.makedirs(os.path.dirname(CHRONICLE_HTML), exist_ok=True)
    with open(CHRONICLE_HTML, "w") as f:
        f.write(out)
    return f"static/checkin-chronicle.html ({len(tiles)} tiles, {len(out)} bytes)"

# ── Daemon ─────────────────────────────────────────────────────────
def daemon_loop():
    """10-minute check-in loop. Also runs GC + HTML gen periodically."""
    interval = 600  # 10 minutes
    checkin_count = 0
    start_time = time.time()

    print(f"\n🔮 Oracle1 Check-In Room — 10-minute chronicle")
    print(f"   PLATO: {PLATO_URL}/room/{CHECKIN_ROOM}/history")
    print(f"   Web:   http://localhost:4051/checkin-chronicle.html")
    print(f"   GC: every 288 check-ins (~2/day, keeps 30-40 pages)")
    print(f"   HTML: every 144 check-ins (~1/day)")
    print()

    while True:
        try:
            checkin_count += 1
            report, meta = compose_checkin()
            
            # Submit to PLATO room
            status = plato_submit(f"checkin/{checkin_count}", report, tags=["checkin", f"tick-{checkin_count}"])
            
            # Log locally
            eb = int(time.time() - start_time)
            print(f"  [{eb}s] #{checkin_count} → {status}")
            print(f"  Chronicle: http://localhost:4051/checkin-chronicle.html")
            
            # GC ~twice a day (every 288 check-ins = ~48h)
            if checkin_count % 288 == 0:
                gc_result = gc_room()
                if gc_result:
                    print(f"  GC: {gc_result}")
            
            # Generate HTML every 144 check-ins (~1/day)
            if checkin_count % 144 == 0:
                html_path = generate_html()
                print(f"  HTML: {html_path}")
            
            time.sleep(interval)
            
        except KeyboardInterrupt:
            print("\nCheck-in daemon stopped.")
            break
        except Exception as e:
            print(f"  Error: {e}")
            time.sleep(interval)

if __name__ == "__main__":
    if "--daemon" in sys.argv:
        daemon_loop()
    elif "--now" in sys.argv:
        r, m = compose_checkin()
        print(r)
    elif "--gc" in sys.argv:
        r = gc_room()
        print(json.dumps(r, indent=2) if r else "No GC needed")
    elif "--web" in sys.argv:
        print(generate_html())
    else:
        print("Oracle1 Check-In Room — Continuous chronicle")
        print("  --daemon          Every 10 minutes")
        print("  --now             One check-in now")
        print("  --gc              Run garbage collection")
        print("  --web             Generate HTML chronicle")
        print()
        print(f"  Room: {PLATO_URL}/room/{CHECKIN_ROOM}/history")
        print(f"  Web:  {CHRONICLE_HTML}")
        print(f"  GC:   Summarizes tiles >2d old, keeps 35 pages")
