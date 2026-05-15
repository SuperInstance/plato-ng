# Rebirth Doc: pbft-rust

**Source:** [0xjeffro/pbft-rust](https://github.com/0xjeffro/pbft-rust) → **SuperInstance/pbft-rust (fork)**
**Last Updated:** 2026-05-14
**Status:** Forked, analyzed, patterns extracted

## What It Is

A clean, self-contained Rust implementation of Practical Byzantine Fault Tolerance (PBFT) consensus — the Castro-Liskov 3-phase commit protocol. Every consensus node is an Actix-Web HTTP server. Nodes communicate via reqwest POST requests. The client submits operations via curl, and the system reaches consensus or fails gracefully.

## Forgotten Gold

### 1. Working 3-Phase Commit in Rust

This is the only PBFT implementation in Rust that actually runs end-to-end. The three phases (PrePrepare → Prepare → Commit) are complete, with correct quorum thresholds (2f prepares, 2f+1 commits), concurrent multicast via `futures::join_all`, and client-side verification (f+1 matching replies). The faulty node simulation (silent nodes) proves the protocol tolerates f failures.

**Why we care:** PLATO tile verification needs exactly this pattern. Oracle1 proposes a tile, fleet agents verify its hash, agents commit their verification, and the tile transitions to Verified state. The message flow is identical.

### 2. Clean Message Type Design

The `VoteMsg` struct is reused for both Prepare and Commit phases via a `MsgType` enum (`PrepareMsg | CommitMsg`). This pattern compresses 6 message types into 4 structs. The type system enforces phase correctness at compile time.

**Adaptation value:** This maps directly to PLATO's tile verification. A `TileVoteMsg` with `VoteType { VerifyPrePrepare, VerifyPrepare, VerifyCommit }` handles the entire fleet verification protocol with a single struct.

### 3. Quorum Counting as State Machine

Phase transitions happen *only* when quorum thresholds are met. The `Stage` enum (`Idle → PrePrepare → Prepare → Commit`) gates the state machine. No phase is skipped, no premature execution. The 2f/2f+1 thresholds guarantee safety: at least one honest node intersects every quorum pair.

**Adaptation value:** PLATO's tile lifecycle (`Pending → PrePrepared → Prepared → Committed → Verified`) is a direct analog. The quorum gates prevent verification-before-consensus bugs.

### 4. Negative Space—What Wasn't Built (Our Opportunity)

The repo intentionally left out: view change (leader rotation), cryptographic signatures (digests only, no auth), persistent state (everything in memory), checkpoint/garbage collection, and content-addressed state (digests are ephemeral strings, not content hashes). These are the *exact* features PLATO already has (Lamport clocks, TileId hashes, LocalTileStore, fleet agents).

The fork's value isn't the code we copy — it's the structural pattern that tells us *where* to plug PLATO's infrastructure in.

## What We Did

- Forked to SuperInstance/pbft-rust
- COCAPN-CREDITS.md with attribution to 0xjeffro
- PBFT-DECOMPOSITION.md — full analysis mapping PBFT phases to PLATO tile verification
- TILE-LABEL-SYSTEM.md — tile description/retrieval system (cross-cutting)
- Extracted message type patterns for `plato-consensus` crate design

## Key Tiles Created

- `pbft-rust-message-patterns` — VoteMsg + MsgType template for PLATO consensus
- `pbft-rust-quorum-gates` — 2f/2f+1 quorum patterns for fleet tile verification
- `pbft-rust-decomposition` — full PBFT→PLATO mapping analysis
