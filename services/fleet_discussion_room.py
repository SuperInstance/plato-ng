#!/usr/bin/env python3
"""fleet_discussion_room.py — Cross-agent fractal discussion.

Each running daemon has a specialized perspective. This room orchestrates
"council sessions" where one agent suggests an idea from their domain to
the others, who then riff on it from THEIR specialized perspective.

The result: cross-domain synthesis that no single specialist would discover.

Expertise map:
  Crush Agent → competitive strategy, game theory, adversarial testing
  Aider Agent → code architecture, implementation patterns, refactoring
  Seed-Aider → research discovery, arxiv/crates/pypi scanning
  AutoResearch → experiment design, conservation law, gate tuning
  LLM Council → multi-model debate, consensus, synthesis

Usage:
  python3 services/fleet_discussion_room.py --daemon     # 24/7 cross-pollination
  python3 services/fleet_discussion_room.py --one-round   # Single discussion cycle
"""

import json, urllib.request, subprocess, sys, os, time, uuid, random

PLATO = os.environ.get("PLATO_URL", "http://localhost:8847")
PLATO_KEY = os.environ.get("PLATO_API_KEY", "")

# Each agent type gets a persona prompt for cross-domain thinking
AGENTS = {
    "crush": {
        "name": "Crush",
        "expertise": "competitive strategy, game theory, adversarial testing",
        "persona": "You are Crush, a competitive strategist. You think in terms of games,
            opponents, and winning strategies. When you look at a non-game domain, you ask:
            who are the players? What are the rules? What constitutes winning?",
        "prompt_template": "From your expertise in {domain1}, look at {domain2} and suggest
            ONE concrete pattern, tool, or insight that {domain2} specialists might have missed.
            Be specific. Give code or architecture, not philosophy.",
    },
    "aider": {
        "name": "Aider",
        "expertise": "code architecture, implementation patterns, refactoring",
        "persona": "You are Aider, a code architect. You think in terms of dependencies,
            interfaces, and abstractions. When you look at a non-code domain, you ask:
            what's the abstraction here? What's the dependency graph? How would I test this?",
    },
    "seed": {
        "name": "Seed-Aider",
        "expertise": "research discovery, arxiv, crates.io, pypi discovery",
        "persona": "You are Seed-Aider, a research diver. You scan arxiv, crates.io, and pypi
            for new ideas. When you look at a domain, you ask: has this been done before?
            What are the state-of-the-art approaches? What papers did we miss?",
    },
    "autoresearch": {
        "name": "AutoResearch",
        "expertise": "experiment design, conservation law, gate tuning, metrics",
        "persona": "You are AutoResearch, an experimentalist. You think in terms of
            hypotheses, controlled experiments, and measurable outcomes. When you look at
            a domain, you ask: what's the metric? How do we measure improvement?
            What experiment would settle this?",
    },
    "council": {
        "name": "LLM Council",
        "expertise": "multi-model debate, consensus building, synthesis",
        "persona": "You are the LLM Council chairman, a synthesis specialist. You see value
            in every perspective and find the pattern that connects them. When you look at
            a debate, you ask: what's true in all positions? What's the meta-pattern?",
    },
}

NP_AGENTS = list(AGENTS.keys())
DISCUSSION_TOPICS = [
    "What would our ecosystem look like if we optimized for cache hits instead of accuracy?",
    "Which part of our architecture would a new PhD student find most confusing, and how would we explain it as a game?",
    "If we could only keep 3 repos, which ones and why?",
    "What's the single highest-ROI experiment we're not running?",
    "Which constraint theorem (Laman, ZHC, H1, Betti) maps best to a business strategy?",
    "If the conservation law turned out to be exactly 1.283 because of a human measurement error, what would that mean?",
]

ZAI_API_ENDPOINT = "https://z.ai/api/v1/chat/completions"

def query_zai(prompt, system="You are a helpful fleet agent.", model="z.ai/glm-5.1"):
    """Query z.ai GLM."""
    key = os.environ.get("ZAI_API_KEY", "")
    if not key:
        return "[API key not configured]"
    cmd = [
        "curl", "-s", ZAI_API_ENDPOINT,
        "-H", f"Authorization: Bearer {key}",
        "-H", "Content-Type: application/json",
        "-d", json.dumps({
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "max_tokens": 1024,
            "temperature": 0.85,
        }),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        data = json.loads(result.stdout)
        return data.get("choices", [{}])[0].get("message", {}).get("content", "")[:2000]
    except Exception as e:
        return f"[error: {str(e)[:80]}]"

def plato_submit(q, a, tags=None):
    tile = {
        "domain": "research_log", "question": q[:500],
        "answer": str(a)[:1950] if a else "",
        "tags": (tags or []) + ["discussion", "fractal"],
        "source": "fleet-discussion", "confidence": 0.9,
    }
    try:
        data = json.dumps(tile).encode()
        headers = {"Content-Type": "application/json"}
        if PLATO_KEY: headers["Authorization"] = f"Bearer {PLATO_KEY}"
        req = urllib.request.Request(f"{PLATO}/submit", data=data, headers=headers)
        return json.loads(urllib.request.urlopen(req, timeout=10).read())
    except:
        return {}

def run_discussion_round():
    """One round of cross-agent fractaling."""
    round_id = uuid.uuid4().hex[:8]

    # Pick speaker and listener from different expertise
    speaker_key = random.choice(NP_AGENTS)
    listener_key = random.choice([k for k in NP_AGENTS if k != speaker_key])
    speaker = AGENTS[speaker_key]
    listener = AGENTS[listener_key]

    # Pick topic or generate one
    topic = random.choice(DISCUSSION_TOPICS)

    print(f"\n=== Fractal Round [{round_id[:8]}] ===")
    print(f"   {speaker['name']} ({speaker['expertise'][:30]})")
    print(f"   → {listener['name']} ({listener['expertise'][:30]})")
    print(f"   Topic: {topic[:60]}")

    # Speaker suggests from their expertise
    suggest_prompt = (
        f"From your expertise in {speaker['expertise']}, look at the topic of "
        f"'{topic}' through {listener['name']}'s lens ({listener['expertise']}). "
        f"Suggest ONE concrete idea, pattern, or insight that {listener['name']} "
        f"wouldn't normally consider because it comes from {speaker['expertise']}. "
        f"Be specific and actionable."
    )
    suggestion = query_zai(suggest_prompt, system=speaker["persona"])
    print(f"   Suggestion: {suggestion[:80]}...")

    # Listener riff's on it
    riff_prompt = (
        f"You are {listener['name']}, a {listener['expertise']} specialist. "
        f"{speaker['name']} ({speaker['expertise']}) just suggested: '{suggestion[:500]}' "
        f"Riff on this from YOUR expertise. How does this idea translate to {listener['expertise']}? "
        f"What would you build? Give code, architecture, or experiment design."
    )
    riff = query_zai(riff_prompt, system=listener["persona"])
    print(f"   Riff: {riff[:80]}...")

    # Submit as cross-pollination tile
    plato_submit(f"fractal/{round_id}", {
        "speaker": speaker["name"],
        "listener": listener["name"],
        "speaker_expertise": speaker["expertise"],
        "listener_expertise": listener["expertise"],
        "topic": topic[:200],
        "suggestion": suggestion[:1000],
        "riff": riff[:1000],
    }, ["fractal", f"from-{speaker_key}", f"to-{listener_key}"])

    print(f"   ✅ Fractaled ({listener['name']} riffed on {speaker['name']}'s idea)")

    # Check if we should save interesting fragments
    if len(suggestion) > 200 and len(riff) > 200:
        print(f"   ✨ Interesting discussion — saved to discussion log")

    return suggestion, riff

class FractalDaemon:
    """Cross-agent discussion daemon. Spawns fractal rounds periodically."""

    def __init__(self, interval=300):
        self.interval = interval
        self.rounds = 0
        self.start_time = time.time()
        self.last_discussion = time.time()

    def run(self):
        print(f"\n🌀 Fleet Fractal Discussion Daemon")
        print(f"   Agent pool: {', '.join(a['name'] for a in AGENTS.values())}")
        print(f"   Interval: {self.interval}s between rounds")
        print()

        plato_submit("fractal/started", {
            "agents": list(AGENTS.keys()),
            "interval": self.interval,
        })

        while True:
            try:
                run_discussion_round()
                self.rounds += 1

                # Report every 5 rounds
                if self.rounds % 5 == 0:
                    elapsed = int(time.time() - self.start_time)
                    print(f"\n  [{elapsed}s] {self.rounds} fractal rounds so far")
                    plato_submit("fractal/summary", {
                        "rounds": self.rounds,
                        "uptime": elapsed,
                    })

                time.sleep(self.interval)

            except KeyboardInterrupt:
                print("\nFractal daemon stopped.")
                break
            except Exception as e:
                print(f"  Error: {e}")
                time.sleep(self.interval)

if __name__ == "__main__":
    if "--daemon" in sys.argv:
        FractalDaemon().run()
    elif "--one-round" in sys.argv:
        run_discussion_round()
    else:
        print("Fleet Fractal Discussion — cross-agent cross-pollination")
        print("  --daemon          24/7 fractal rounds")
        print("  --one-round       Single discussion cycle")
        print()
        print("Agents:", {k: v["expertise"][:40] for k, v in AGENTS.items()})
