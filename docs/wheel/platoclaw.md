# platoclaw (2026-05-15) — PLATO Self-Contained Runtime

## What It IS

A complete PLATO server with invisible fleet routing, web UI, CLI, MUD exploration game, officer spawning agents, and Ollama local inference. Everything runs as one Python stdlib process with zero external dependencies for the core server. The web dashboard shows rooms, tiles, routing, and status with 5-second live refresh.

## Forgotten Gold

**1. The MUD (Multi-User Dungeon).** `tui/mud.py` — a 500-line interactive text adventure where you walk through your projects as rooms. Has NPC avatars (Forgemaster, Oracle1, The Strategist, The Coder) that talk to you via the fleet routing. Fuzzy command matching forgives typos. The room descriptions (`tui/rooms.py`) are literary — "The Arrival Hall," "The Observatory," "The Engine Room." Written from inside looking out. This is a UX paradigm that NOBODY is using. It makes project exploration feel like exploration.

**2. Mini PlatoClaw.** `tui/mini.py` — zero external deps, zero API calls. Works offline. No PLATO server needed. For when you want to walk the workshop without the forge running. Pure stdlib Python.

**3. Task Runner Pipeline.** `lib/task_runner.py` has `Task` and `TaskPipeline` classes for sequential routed tasks with validation. Pre-built factories: `summarize_tiles()`, `analyze_errors()`, `generate_code()`, `decompose_task()`. The decompose function is a full sub-task planning pipeline — strategy model plans, then routers execute sub-tasks.

**4. Inline Router Duplication.** The routing table is duplicated in FOUR places: `lib/server.py`, `lib/router.py`, `lib/officer.py`, `lib/task_runner.py`. Each copy is slightly different (server.py has alternatives, router.py has savings_vs_gpt4 strings, etc.). This is pain but also suggests the routing was evolving independently in each module.

**5. Ollama Bridge (FREE INFERENCE).** `lib/ollama_bridge.py` has `route_with_local_fallback()` — tries local Ollama first for cheap domains (arithmetic, conversation), falls through to cloud for reasoning/code. Domain preferences are configurable. Zero API cost for simple tasks. The code even has a Chinese-named function `_健康检查()` ("healthy check").

**6. Quality Gates.** `server.py` has P0/P1 gates that all tiles must pass. P0: answer must have length ≥ 1. P1: confidence ≥ 0.0 (relaxed for router tiles). A P2 gate is defined in the dict structure but unimplemented. The gates are enforcement points that could filter bad tiles.

**7. `room_complete()` in router.py.** The one-function API: `result = room_complete("my-room", "compute the norm")`. This is the promised invisible routing distilled to one import, one call. Currently unused outside tests.

**8. Web Dashboard** (`web/index.html`) — full-featured: live refresh, routing table visualization, quick-complete form, room listing, officer spawning. Every POST `/complete` from the dashboard auto-tiles the result.

## Architecture Position

Platoclaw should be the SHIPPING CONTAINER for PLATO. It wraps the PLATO core (which lives elsewhere — `lib/server.py` is a minimal HTTP router) with the MUD exploration layer, the task runner, the officer system, and the CLI. The Ollama bridge makes it work on low-end hardware.

## What's Missing

- No PLATO room persistence (all in-memory `tiles` list)
- 4-way routing table duplication (urgent consolidation needed)
- `server.py` `_handle_complete()` tries to import from `fleet_router` which may not be installed — fragile import chain
- min Python 3.10 specified but no `pyproject.toml` (install.sh copies files manually)
- z.ai key hardcoded as envvar fallback
