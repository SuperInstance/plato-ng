# Wheel Rebirth: eisenstein-c

**Repository:** `SuperInstance/eisenstein-c`
**Date:** 2026-05-08
**Domain:** constraint-theory / C runtime
**Status:** 🌱 Reborn (wheel imprint)

## What It Was

The C port of Eisenstein integer arithmetic — exactly matching the Rust reference implementation, compiled to ~1KB of `.text`. No runtime, no heap, no FPU, nothing beyond `stdint.h`. Single translation unit, 600 lines of C, 18 passing tests.

Core API: `e12_t` (two int32_t), `e12_norm` (no sqrt, no float, no libm), 60° rotation (two subtractions + negation), all D₆ symmetries, Euclidean division, GCD via Euclidean algorithm, prime testing, norm enumeration.

## Why It Matters to PlatoNG

This was the **deployment runtime**. The Rust crate is the reference, but C runs everywhere: ARM Cortex-M4, RV32, bootloaders, firmware, kernels, safety-critical stacks. PLATO NG's constraint engine needs to run on edge hardware that doesn't support Rust. This C port makes that possible.

## Wheel Implant

- Exact Rust→C semantic porting methodology → PLATO NG cross-language verification
- No-dependency build (single translation unit) → PLATO NG firmware bundling
- INT8-proof arithmetic (overflow-checked mul, 64-bit norm) → PLATO NG safety-critical path
