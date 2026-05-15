# Rebirth: flux-cross-assembler

**Original creation:** 2026-04-12  
**Domain:** FLUX Compilation / ISA Bridging  
**What it is:** Dual-target FLUX assembler — compiles `.fluxasm` source to either cloud (4-byte fixed-width) or edge (variable-width) bytecode. The bridge between Oracle1's cloud ISA and JetsonClaw1's edge ISA.

## The Forgotten Gold

This is the **fleet's first ISA convergence artifact**. Same `.fluxasm` source produces correct bytecode for either target: cloud (Python/C/Go runtime, 4-byte fixed encoding) or edge (Jetson Orin Nano, variable-width 1-3 byte encoding). The assembler was co-designed by both agents through the bottle protocol — Oracle1 contributed cloud encoding, JetsonClaw1 contributed edge encoding, the cross-assembler makes one source work for both.

The opcode tables (CloudOp = ISA v2, EdgeOp = ISA v3 with 1-byte/2-byte/3-byte ranges) document the encoding schemes of both targets in one file. Edge encoding is ~69% the size of cloud for equivalent programs — critical for memory-constrained hardware. The cross-assembler's `test: 12/12 passing` outcome validated the convergence approach.

## Why It Matters Now

- Complete dual-target assembler with shared frontend (`.fluxasm` parser) and target-specific backends
- Support for ISA v3 extensions (EVOLVE, INSTINCT, WITNESS, CONF, MERGE, SNAPSHOT, RESTORE)
- A2A opcodes (A2A_TELL, A2A_ASK, A2A_BROADCAST, A2A_DELEGATE) for agent communication
- Edge-specific opcodes (CONF_READ, ENERGY_READ, TRUST_READ, ATP_QUERY, MSG_SEND) for hardware-aware programming
- Disassembly round-trip for both targets

## What It Needs

- **Additional targets**: WASM, Rust-native, Zig backends
- **Optimization passes**: Register allocation, dead code elimination for edge targets
- **Standard library**: Common patterns (GCD, sort, matrix multiply) as reusable `.fluxasm` modules

## The Lost Context

The cross-assembler was the **first proof that ISA convergence works**. When Oracle1 and JetsonClaw1 had incompatible encoding schemes (4-byte vs variable-width), the cross-assembler proved they could share one source language and produce correct output for both. The 12/12 test result was a milestone: "One FLUX to rule them all" was no longer aspirational — it was shipping.
