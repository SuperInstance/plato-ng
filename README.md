# PLATO-NG

Next-generation PLATO: a Turing-complete application runtime where everything is a loop or a single run.

## Architecture

**Every application is a collection of Loop Rooms.** A Loop Room is a BEAM GenServer that receives tiles, processes them through an algorithmic or agentic pipeline, and writes result tiles. Two flavors:

- **Algorithmic rooms** — deterministic, no LLM. Game rules, state machines, render pipelines, search algorithms.
- **Agentic rooms** — have a claw+soul+memory. Strategy, game-master, code generation, agent twins.

**The conservation law:** γ + H = 1.364 - 0.159·log(V) — the invariant underlying all fleet state.

## Running Services

| Service | Port | Description |
|---------|------|-------------|
| MUD Server | 7777 | 22-room explorable PLATO lobby with Game Arena |
| PLATO-MUD Bridge | — | Polls PLATO rooms, pushes descriptions to MUD |
| Perpetual Daemon | — | Continuous experiments, publishes to PLATO |
| Game Rooms | — | Tic-tac-toe tournament engine (600 games in 2s) |

## Quick Start

```bash
# Start the MUD
python3 services/mud_telnet.py

# In another terminal, connect
telnet localhost 7777
# type: look → portal → west → gm start → play

# Run game tournaments
python3 games/tic_tac_toe_room.py
```

## Repos Decomposed Into This Architecture

- **sunfish** (thomasahle, 500-line chess engine) — 1:1 room mapping
- **python-chess** (5,000-line library) — bridge pattern for external engines
- **tic-tac-toe** (our build) — algorithmic tournament, agentic post-game analysis

## Key Documents

- `docs/BEDROCK-ARCHITECTURE.md` — 5 invariants, 5 pilings, hardware adaptation layer
- `docs/LOOP-ROOM-SPEC.md` — the universal primitive specification
- `docs/GAME-DECOMPOSITION-LESSONS.md` — converting open source games into PLATO rooms
- `docs/UNIFIED-THEORY.md` — 5 theorems of fleet health
- `docs/CONSERVATION-LAW-v2.md` — γ + H = 1.364 - 0.159·log(V)
- `docs/specs/loop-room.gleam` — Gleam GenServer draft

## License

MIT
