# Chess Engine — Rust Bitboard Chess

**Repo #82 · May 8, 2026**

## What It Is

A Rust chess engine (forked from vdmo/chess) with bitboard representation, full move generation, alpha-beta search with iterative deepening, quiescence search, transposition tables (1M entries Zobrist-hashed), late move reductions, null-move pruning, MVV-LVA capture ordering, killer moves, history heuristics, and enhanced evaluation with piece-square tables. Estimated 1800-2000 ELO at v0.3.0. UCI protocol for GUI integration. ~4000 lines.

## Fleet Relevance

Why does the fleet contain a chess engine? Because constraint satisfaction and game search share a deep mathematical structure. The transposition table patterns (Zobrist hashing, TT-bound types, replacement strategies) are directly transferable to fleet constraint caching. The alpha-beta framework is a constraint propagation algorithm. MVV-LVA ordering mirrors constraint prioritization. Killer moves map to hot constraint paths.

## Architecture

12 × u64 bitboards, incremental Zobrist hash updates, ray-based sliding move generation, state stack for make/unmake with castling/en-passant/promotion tracking. Search uses PV-extraction with aspiration windows (planned). The Perft test suite validates move generation correctness at depth 5+. A native egui GUI ships alongside the UCI interface.

## Why It Matters

Chess engines are the purest lab for search, pruning, and evaluation heuristics in a constrained state space. Every pattern developed here — TT caching, move ordering, forward pruning — has a direct analog in fleet constraint evaluation. This is not a side project. It's a constraint theory laboratory running 1800-ELO experiments that feed back into fleet kernel design.
