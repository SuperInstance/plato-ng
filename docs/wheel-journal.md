# Wheel Journal — Comprehensive Finding Log

**Session:** 2026-05-15 | **Archaeologist:** Subagent (depth 1)  
**Scope:** Repos #92–94 (automerge, federation-protocol, plato-ng)

---

## Journal Entry: The Final Three — CRDT, Federation, and the Living System

This was the last batch. Three repos that span the full arc of the SuperInstance fleet: an external CRDT library ready for PLATO integration (automerge), a minimal federation spec (federation-protocol), and the mature system itself (plato-ng).

### #92: automerge — The CRDT That Was Never Wired In

The Cocapn fork of automerge is an archaeological gem. The decomposition doc (`AUTOMERGE-DECOMPOSITION.md`) is rigorous — it maps every Automerge feature to a PLATO need, identifies the negative space (no verification, no semantic content, no lifecycle, no discovery), and sketches an integration path. The `TILE-LABEL-SYSTEM.md` doc is even more valuable — it describes a self-validating retrieval system where tile perspectives are beta-tested by random agents before promotion. This was written specifically for PLATO's tile system.

**What's missing:** The actual code. The fork exists, the analysis is complete, the credits are written, but there's no `plato-crdt` crate, no NIF, no rustler bridge. The integration requires someone to write the glue.

### #93: federation-protocol — The 32-Line Spec That Should Be More

This is the smallest repo in the fleet — one file, 32 lines. But those 32 lines encode a falsifiable claim about cross-fleet coordination: two PLATO instances exchanging coupling summaries (spectral gap, agent count, health) should agree on each other's state. If they don't, one is wrong. The conservation law detects the liar.

**What's missing:** The falsification test harness. The event type definition. The coupling room schema. Everything builds on existing infrastructure (event bus + conservation monitor) but nothing explicitly federates two PLATO instances.

### #94: plato-ng — The Living System Meets Its Documentation

88 wheel docs, ~4500 lines of Python across 100+ files, 58K tiles on :8847, 9 expert rooms, 4 game rooms, a 22-room MUD, a conservation law with R²=0.9602, an event bus governing 6 room types, a memory module closing Crush Gap 3, and a sqlite-tile-store that turns every PLATO interaction into a database query.

**The gap:** The docs describe a future (Gleam on BEAM, TIC-80 rendering, hardware agents, tripartite coordination) that doesn't exist yet. The code describes a present (Python rooms, MUD telnet, REST APIs, experimentation) that works today. The wheel docs are a bridge between them — the fossils show what was built, what was spec'd, and what needs connecting.

### Summary: State of the Fleet

| Repo | Status | Critical Next Action |
|------|--------|---------------------|
| Automerge | Analyzed, fork exists | Create `plato-crdt` crate + rustler NIF |
| Federation Protocol | 32-line spec | Build falsification test harness + event type |
| plato-ng | Running | Wire sqlite-tile-store into gate pipeline |

**Total repos analyzed across this archaeological session: 94** — from AI-Writings (March 8, 2026) through plato-ng (May 15, 2026). The seed to the tree.

---

## Journal Entry: The Routing Triad — Fleet, Runtime, and Bridge

### #95: fleet-router — The Critical Angle Table Is the IP

Fleet-router was created YESTERDAY (2026-05-14) so most of it is known. But the forgotten gold runs deeper than the README suggests:

**The Savings API** (`GET /v1/savings`, `calculate_savings()`) is production-ready but undeployed. It tracks cumulative cost with per-model breakdown and computes savings vs GPT-4. This is the evidence the fleet needs to justify itself.

**The OpenAI-compatible endpoint** (`POST /v1/chat/completions`) is the real treasure. Drop-in URL swap — change your base URL to `localhost:8100/v1` and every OpenAI tool gets fleet routing automatically. This is more transformative than the native API.

**The critical angle data structure** deserves attention: `CriticalAngle` has confidence levels (HIGH/MEDIUM/LOW), source tracking, and measured dates. But only 4 of 30+ tested models are registered. The `accuracy` property returns hardcoded values, not computed from the angle data.

**F13 thinking model support** is already baked into `CompletionResult.text` — content fallback to reasoning_content. Invisible. Working.

**Critical pain:** The routing table is the IP but it lives as an inline dict in `angles.py`, then duplicated (with drift) in 4 places across platoclaw. It should be extracted to a shared package.

### #96: platoclaw — The Runtime Nobody Knows Exists

Platoclaw is the most complete single-package product in the fleet. A PLATO server, CLI, web dashboard, MUD game, Ollama bridge, task runner, and officer system — all in one directory with zero external deps.

**The MUD is the hidden killer app.** `tui/mud.py` is a 500-line interactive text adventure where you walk through projects as rooms. NPC avatars (Forgemaster, Oracle1) talk via fleet routing. Room descriptions are literary. Fuzzy matching forgives typos. Mini PlatoClaw (`tui/mini.py`) works completely offline, zero deps, zero API calls.

**The Task Runner Pipeline** (`lib/task_runner.py`) has `TaskPipeline` with pre-built factories: `summarize_tiles()`, `analyze_errors()`, `generate_code()`, `decompose_task()`. The decompose function is a full sub-task planning pipeline — strategy model decomposes, then routes each sub-task to the right model.

**Ollama Bridge** (`lib/ollama_bridge.py`) means free local inference for simple tasks. Domain routing preferences map arithmetic→tinyllama, conversation→tinyllama, reasoning/code→cloud. `route_with_local_fallback()` tries local first. Zero API cost.

**Critical pain:** Routing table duplicated 4 ways across the lib files with slight drifts. No PLATO persistence (all in-memory). The `_handle_complete()` imports from `fleet_router` which may not be installed.

### #97: plato-mcp — 10 Tools, Not 6

The README and pyproject.toml say "6 MCP tools." The code has **10**. The extras are breathtaking: `conservation_check` (fleet conservation law), `memory_remember/recall` (Ebbinghaus crystallized memory), and `game_play` (4 algorithmic games).

**Cross-pollination from plato-ng** is the pattern: dynamically import from `/tmp/cross-pollinate/plato-ng` via `importlib.util.spec_from_file_location()`. Lazy-loading means the server doesn't crash if plato-ng is missing — it only fails when cross-pollinated tools are called.

**The Memory Module** (`services/memory.py`) supports valence (emotional salience affecting half-life). `MemoryCrystal.crystallize()` creates lossy reconstructions. `recall()` returns confidence based on actual Ebbinghaus retention. This is cognitive architecture, not database.

**Game Rooms** with algorithmic strategies (aggressive, defensive, random, positional, mobility) — no LLM per move. Pure Python. Four formatters with game-specific output.

**Critical pain:** PLATO URL config defaults to `http://147.224.38.131:8847` (an external VPS) while platoclaw defaults to `localhost:8847`. No authentication on the MCP port. Lazy load path is fragile.

### Summary: The Final 3

| Repo | Created | Forgotten Gold | Critical Next Action |
|------|---------|---------------|---------------------|
| fleet-router | 2026-05-14 | Savings API, OpenAI-compatible endpoint, F13 support | Extract routing table to shared package |
| platoclaw | 2026-05-15 | MUD, Task Pipeline, Ollama Bridge, Web Dashboard | Consolidate 4x routing duplication, add tile persistence |
| plato-mcp | 2026-05-15 | 10 tools (not 6), conservation/memory/games, cross-pollination | Proper packaging of plato-ng as importable modules |

**Total repos analyzed: 97** — from AI-Writings (March 8) through plato-mcp (May 15). The full arc from first experiment to MCP bridge.
