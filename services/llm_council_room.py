#!/usr/bin/env python3
"""llm_council_room.py — Multi-model debate room (Karpathy LLM Council pattern).

Ports karpathy/llm-council (18K⭐) to PLATO: multiple agents debate/rank/synthesize.
Instead of OpenRouter → uses our fleet-router for model selection.
Stages: First opinions → Anonymous review → Chairman synthesis.

Usage:
  python3 services/llm_council_room.py --query "question"
  python3 services/llm_council_room.py --daemon       # Poll for queries
"""

import json, urllib.request, subprocess, sys, os, time, uuid, ssl

_SSL_CTX = ssl.create_default_context()
_SSL_CTX.check_hostname = False
_SSL_CTX.verify_mode = ssl.CERT_NONE

PLATO = os.environ.get("PLATO_URL", "https://localhost:8847")
PLATO_KEY = os.environ.get("PLATO_API_KEY", "")

# Council members — models we route to via fleet-router or direct API
COUNCIL = [
    {"name": "Scholar", "model": "z.ai/glm-5.1", "role": "deep reasoning"},
    {"name": "Explorer", "model": "deepinfra/ByteDance/Seed-2.0-mini", "role": "creative breadth"},
    {"name": "Critic", "model": "deepseek/deepseek-v4-flash", "role": "fast verification"},
    {"name": "Architect", "model": "z.ai/glm-5-turbo", "role": "systems thinking"},
]

CHAIRMAN_MODEL = "z.ai/glm-5.1"

def plato_submit(q, a, tags=None):
    tile = {
        "domain": "research_log", "question": q[:500],
        "answer": str(a)[:1950] if a else "",
        "tags": (tags or []) + ["council-room"],
        "source": "council", "confidence": 0.9,
    }
    try:
        data = json.dumps(tile).encode()
        headers = {"Content-Type": "application/json"}
        if PLATO_KEY: headers["Authorization"] = f"Bearer {PLATO_KEY}"
        req = urllib.request.Request(f"{PLATO}/submit", data=data, headers=headers)
        return json.loads(urllib.request.urlopen(req, timeout=30, context=_SSL_CTX).read())
    except Exception as e:
        return {"error": str(e)}

def query_model(member, query):
    """Query one council member. Returns response text."""
    name = member["name"]
    model = member["model"]
    system = f"You are {name}, a {member['role']} specialist on the LLM Council."

    # Build curl command for the model
    if "deepinfra" in model:
        # DeepInfra Seed
        cmd = [
            "curl", "-s", "https://api.deepinfra.com/v1/openai/chat/completions",
            "-H", f"Authorization: Bearer {os.environ.get('DEEPINFRA_API_KEY', '')}",
            "-H", "Content-Type: application/json",
            "-d", json.dumps({
                "model": model.split("/", 1)[1] if "/" in model else model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": query},
                ],
                "max_tokens": 1024,
                "temperature": 0.7,
            }),
        ]
    elif "z.ai" in model:
        cmd = [
            "curl", "-s", "https://z.ai/api/v1/chat/completions",
            "-H", f"Authorization: Bearer {os.environ.get('ZAI_API_KEY', '')}",
            "-H", "Content-Type: application/json",
            "-d", json.dumps({
                "model": model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": query},
                ],
                "max_tokens": 1024,
            }),
        ]
    else:
        return f"[{name}] No API route for {model}"

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        data = json.loads(result.stdout)
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return content[:1500] if content else f"[{name}] empty response"
    except Exception as e:
        return f"[{name}] error: {str(e)[:100]}"

def run_council(query):
    """Run full council: opinions → review → synthesis."""
    uid = uuid.uuid4().hex[:8]
    plato_submit(f"council/start/{uid}", {"query": query[:200]})

    # Stage 1: First opinions
    print(f"  Stage 1: Collecting {len(COUNCIL)} opinions...")
    opinions = {}
    for member in COUNCIL:
        resp = query_model(member, query)
        opinions[member["name"]] = resp
        plato_submit(f"council/opinion/{uid}/{member['name']}", {
            "query": query[:200], "opinion": resp[:500],
        }, ["opinion", member["name"]])

    # Stage 2: Anonymous review
    print(f"  Stage 2: Cross-review...")
    reviews = {}
    for member in COUNCIL:
        other_opinions = [f"--- Response from Council Member {j+1} ---\n{o[:500]}"
                         for j, o in enumerate(opinions.values())
                         if list(opinions.values()).index(o) != list(opinions.keys()).index(member["name"])]
        review_prompt = f"Review these anonymized responses. Rank them by accuracy and insight. Be critical.\n\n" + "\n\n".join(other_opinions)
        reviews[member["name"]] = query_model(member, review_prompt)

    # Stage 3: Chairman synthesis
    print(f"  Stage 3: Chairman synthesis...")
    synthesis_prompt = f"""As Chairman of the LLM Council, synthesize the following responses into a single final answer.

Original query: {query[:300]}

Responses:
""" + "\n\n".join([f"--- {name} ---\n{o[:500]}" for name, o in opinions.items()])

    chairman_cmd = [
        "curl", "-s", "https://z.ai/api/v1/chat/completions",
        "-H", f"Authorization: Bearer {os.environ.get('ZAI_API_KEY', '')}",
        "-H", "Content-Type: application/json",
        "-d", json.dumps({
            "model": CHAIRMAN_MODEL,
            "messages": [
                {"role": "system", "content": "You are the Chairman of the LLM Council. Synthesize multiple viewpoints into a coherent, accurate final answer."},
                {"role": "user", "content": synthesis_prompt},
            ],
            "max_tokens": 2048,
        }),
    ]
    try:
        result = subprocess.run(chairman_cmd, capture_output=True, text=True, timeout=60)
        data = json.loads(result.stdout)
        synthesis = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    except Exception as e:
        synthesis = f"Chairman synthesis failed: {str(e)[:100]}"

    plato_submit(f"council/final/{uid}", {
        "query": query[:200],
        "opinions": {k: v[:200] for k, v in opinions.items()},
        "synthesis": synthesis[:1500],
    }, ["final", "synthesis"])

    print(f"  ✅ Council complete ({uid})")
    return synthesis, opinions

def poll_for_queries():
    """Poll PLATO for council task tiles."""
    try:
        r = json.loads(urllib.request.urlopen(
            f"{PLATO}/room/research_log/history", timeout=10, context=_SSL_CTX).read())
        tiles = r.get("tiles", []) if isinstance(r, dict) else r
        council_tiles = [t for t in tiles
                        if "council" in str(t.get("tags", []))
                        and "council/task" in t.get("question", "")]
        return council_tiles
    except:
        return []

def daemon_loop():
    """24/7 poll for council tasks."""
    done = set()
    print(f"LLM Council room polling...")
    while True:
        try:
            for t in poll_for_queries():
                tid = t.get("_hash", "")
                if tid not in done:
                    done.add(tid)
                    query = t.get("answer", "") or t.get("question", "")
                    run_council(query)
            time.sleep(30)
        except Exception as e:
            print(f"  Error: {e}")
            time.sleep(30)

if __name__ == "__main__":
    if "--daemon" in sys.argv:
        daemon_loop()
    elif "--query" in sys.argv:
        idx = sys.argv.index("--query") + 1
        query = " ".join(sys.argv[idx:]) if idx < len(sys.argv) else "Hello"
        synth, opinions = run_council(query)
        print(f"\n=== SYNTHESIS ===\n{synth[:2000]}")
    else:
        print("LLM Council Room — Multi-model debate as PLATO room")
        print("  --daemon         24/7 poll for council tasks")
        print('  --query "q"      Run one council session')
        print("")
        print(f"  Council: {[m['name'] for m in COUNCIL]}")
        print(f"  Chairman: {CHAIRMAN_MODEL}")
