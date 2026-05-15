# PLATO-NG — Loop Room Architecture

**Source:** `SuperInstance/plato-ng`  
**Soul:** Next-gen PLATO: Loop Room architecture with MUD lobby, game rooms, and tools  
**Date analyzed:** 2026-05-15 | **Status:** LIVING — we're in it

## What It Is

PLATO-NG is the mature PLATO system after the Loop Room primitive crystallized. Everything is a loop or a single run. Three room types (algorithmic, agentic, refiner). A conservation law (γ+H = 1.283 - 0.159·log(V), R²=0.9602) as the system's mathematical bedrock. A 22-room explorable MUD on port 7777. An event bus with 6 event types connecting rooms. A governance layer with 4 roles. An agent twin memory pipeline (Crush Gap 3 closed). Expert rooms — 9 living domain experts with 4D accumulation. And the perpetual daemon running continuous experiments.

## What Actually Exists (vs. What the Docs Describe)

The fossil record is exceptional. 88 wheel docs in `/docs/wheel/`, each tracking a repo or concept through its lifecycle. But there's a gap between what's documented and what's implemented:

**EXISTS:** The MUD server (22 rooms, telnet on :7777), the conservation law (core/conservation.py, R²=0.9602), the event bus (services/pubsub.py, 6 event types), governance (4 roles, policies per room), expert rooms (9 living experts in expertise/), agent twin memory (services/memory.py with Ebbinghaus decay), perpetual daemon (scripts/perpetual-daemon-v2.py), game rooms (checkers, connect-four, othello, tic-tac-toe), loop room spec (docs/research/LOOP-ROOM-SPEC.md), full bedrock architecture docs.

**DOES NOT YET EXIST (but is spec'd):** The Gleam BEAM migration (all rooms still Python), the TIC-80 render adapter (schema designed, no code), SCUMMVM adapter (mapping doc only), the Tripartite Agent system (architecture designed, rooms exist conceptually), the Hardware Agent chip (spec designed, no silicon), the Federated coupling protocol (spec only, 32 lines).

## The Forgotten Gold

Three things buried in this repo that aren't getting enough attention:

1. **The sqlite-tile-store room** (`rooms/sqlite-tile-store.py`). This is a complete PLATO-native database room — every tile is a row, every room is a table, queries are pattern-matched across tags and domains. Full CRUD + FTS5 full-text search. Written and working. This room IS the database layer for everything else. It's not wired into the gate pipeline or any other service yet.

2. **The mythos v2 bridge** (`services/mythos_v2.py`). The original plato-mythos v0.1.0 was a PyTorch neural architecture *inspired* by PLATO. v2 flips it: the expert rooms ARE real. The PyTorch version becomes optional training data. `generate_weights_from_tiles()` lets you export accumulated expert data back into neural format. This bridge between symbolic (real PLATO rooms) and subsymbolic (neural weights) hasn't been run in production.

3. **The Bedrock Architecture doc** (`docs/research/BEDROCK-ARCHITECTURE.md`). This is a complete, coherent vision document mapping every component to a BEAM/Gleam migration target. It identifies 5 invariants (conservation law, canonical decomposition, BEAM actor model, MUD-as-face, human casting call), 12 languages as precalculated solutions, and 5 pilings (hardware abstraction, dynamic backend selection, per-human resource budgeting, agent twin factory, human-traceable logic). The migration plan is comprehensive but **no Gleam code exists yet**.

## Rebirth Path

The repo is mature and alive. Rebirth is about connecting what's built:

1. **Wire sqlite-tile-store into the gate pipeline** — every submitted tile should pass through the database room, making the tile corpus searchable via FTS5
2. **Run mythos v2 in production** — route expert room tiles through `Mythos.consult_chain()` and export accumulated weights
3. **Build the Gleam Loop Room** — port one room (game/ttt) to Gleam as proof of the BEAM migration
4. **Complete the TIC-80 adapter** — schema is designed, the generator logic is written in pseudocode, implement `plato_tiles_to_tic80()`
5. **Federation the event bus** — add `fleet/coupling-summary` event type and the cross-fleet coupling room

The system works. 58K tiles. 99.9% conservation compliance. 9 expert rooms accumulating 4D data. The next step isn't building — it's connecting.
