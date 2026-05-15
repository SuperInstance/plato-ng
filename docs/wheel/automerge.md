# Automerge — CRDT Decomposition for PLATO

**Source:** `SuperInstance/automerge` (fork of automerge/automerge, 6,270★)  
**Soul:** A JSON-like data structure (CRDT) for concurrent multi-writer editing — merge without coordination  
**Date analyzed:** 2026-05-15 | **Status:** Rebirth candidate

## What It Is

Automerge is a CRDT library (Conflict-free Replicated Data Type) with three layers: (1) `automerge-core` in Rust — the CRDT engine handling change tracking, compression, and sync; (2) `automerge-wasm` — WebAssembly bindings for browsers; (3) `automerge-repo` — P2P sync layer via WebSocket and WebRTC. Think PostgreSQL for local-first apps: it lets multiple agents edit the same document concurrently and merge automatically, no coordination needed.

## The Forgotten Gold

**The Cocapn fork already exists.** The repo at `/tmp/arch-automerge` already has `COCAPN-CREDITS.md` (listing PLATO tile semantics, constraint verification, E12 coordinate CRDTs, lifecycle management as Cocapn additions), `AUTOMERGE-DECOMPOSITION.md` (full architectural analysis), and `TILE-LABEL-SYSTEM.md` (self-validating zero-shot retrieval). This fork was prepared but **never integrated into plato-ng.**

Three specific values buried here:

1. **CRDT Perspectives for Tiles.** Currently, PLATO tiles are "last-write-wins." When two agents supersede the same tile, one overwrites the other. Automerge maps would let MULTIPLE agents edit the SAME tile's perspectives concurrently — Forgemaster adds `technical-compact`, Oracle1 adds `why-not-alternative`, and they merge. This would make the Tile Label System's perspective layer a co-authored artifact, not single-author.

2. **P2P Fleet Sync for Ephemeral State.** Our I2I protocol is git-based (commit + push + pull). Automerge-repo is lighter — send deltas, not full commits. For real-time fleet coordination (agent heartbeat, live collaboration tiles), a CRDT sync layer over WebRTC would let agents discover each other's working state without touching git.

3. **The E12 Terrain CRDT.** The decomposition doc sketches terrain-indexed CRDT documents — tiles organized by E12 coordinates merge autonomously while respecting spatial semantics. This is the grail: a PLATO room whose tiles self-organize by position AND merge without conflict.

## Rebirth Path

The automerge crate lives in `/tmp/arch-automerge/rust/automerge/` as a workspace member. Rebirth means:

1. **Extract** `plato-crdt` crate — wraps automerge with E12-aware CRDT logic, PLATO tile schema, and constraint verification hooks
2. **Write the NIF** — expose `plato-crdt` as a rustler NIF for Gleam rooms (the migration target)
3. **Integrate with Refiner** — when two agents supersede the same tile concurrently, Refiner orchestrates the CRDT merge instead of rejecting one
4. **Ship as `plato-crdt`** — published to crates.io as a standalone PLATO plugin

The bones are clean, the analysis is done, the credits are written. Someone just needs to code the bridge.
