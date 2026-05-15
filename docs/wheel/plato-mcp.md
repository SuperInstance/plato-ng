# plato-mcp (2026-05-15) — PLATO as MCP Tools

## What It IS

A FastAPI server (port 8300) that exposes PLATO rooms as 10 MCP (Model Context Protocol) tools. Any MCP-compatible framework — LangGraph, OpenAI Agents SDK, Strands, n8n, Claude Code — can read rooms, write tiles, search knowledge, route queries, check conservation, remember/recall with Ebbinghaus decay, and play algorithmic games. This is the compatibility bridge to the entire agent ecosystem.

## Forgotten Gold

**1. 10 Tools, Not 6.** The README says "6 MCP tools" but the code has 10. The extras are breathtaking: `conservation_check` (fleet conservation law from plato-ng), `memory_remember`/`memory_recall` (Ebbinghaus forgetting curve crystallized memories), and `game_play` (tic-tac-toe, checkers, connect-four, othello with algorithmic strategies). These are plato-ng cross-pollinations that were never announced.

**2. Cross-Pollination from plato-ng.** `server.py` dynamically imports from `/tmp/cross-pollinate/plato-ng` via `importlib.util.spec_from_file_location()`. It pulls in:
- `core/conservation.py` — the gamma+H = 1.283 - 0.159\*log(V) conservation law with R²=0.9602
- `services/memory.py` — MemoryCrystal with content → Tile → crystallize → recall pipeline. Supports valence (emotional salience that affects half-life). Returns confidence based on Ebbinghaus decay retention.
- `games/tic_tac_toe_room.py`, `checkers_room.py`, `connect_four_room.py`, `othello_room.py` — algorithmic strategy games (NO LLM per move, pure Python strategies)

**3. The Game System.** `tool_game_play()` routes to game modules that play algorithmic games. Strategies are "aggressive", "defensive", "random", "positional", "mobility". Each game has `_format_*_result()` with game-specific output (ttt has board display, checkers has pieces remaining, etc.). The games are structural exercises — they test constraint satisfaction.

**4. PLATO URL Config.** The server defaults to `http://147.224.38.131:8847` (an external IP!) while platoclaw defaults to `localhost:8847`. This suggests PLATO was deployed on a remote VPS at some point and the MCP server pointed outward. The history of that deployment is lost.

**5. Memory Crystal.** `memory_remember()` takes content + valence (0.0-1.0). Higher valence = longer half-life. The `MemoryCrystal` stores memories as lossy reconstructions with constraint sets. Recall returns reconstruction + confidence based on actual retention. This is a cognitive architecture, not a database.

**6. Version Bump.** `pyproject.toml` says 0.1.0 but `server.py` says "version": "0.2.0" in the FastAPI app title. Someone was iterating in place.

**7. Lazy Module Loading.** `_load_module()` uses `importlib.util.spec_from_file_location()` with sys.modules caching. Modules are loaded on first use (lazy singleton pattern via `_conservation`, `_memory_module`, `_games_cache`). This means the server doesn't crash if plato-ng is missing — it only fails when you call the cross-pollinated tools.

## Architecture Position

Plato-mcp is the PUBLIC FACE of PLATO. While platoclaw is the local runtime, plato-mcp is how any external agent framework uses PLATO. It should live alongside platoclaw on the same server, or be deployed at a stable URL where MCP clients can reach it.

## What's Missing

- Lazy load path `/tmp/cross-pollinate/plato-ng` is fragile — needs proper packaging
- `plato-ng` modules are assumed at hardcoded paths (not pip-installable)
- No authentication (anyone who hits port 8300 can write tiles)
- Game formatter `_ttt_board_from_moves()` reconstructs final board but formats as 2D list — inconsistent with other formatters
- No token tracking on MCP tool calls
