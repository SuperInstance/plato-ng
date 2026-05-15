# Wheel Rebirth: eisenstein-do178c

**Repository:** `SuperInstance/eisenstein-do178c`
**Date:** 2026-05-08
**Domain:** constraint-theory / certification
**Status:** 🌱 Reborn (wheel imprint)

## What It Was

A DO-178C Level A certification evidence package for Eisenstein integer arithmetic. 81 Coq theorems covering ~24 of 31 Level A objectives with zero axioms and full traceability from requirements to proofs.

Four proof files: eisenstein-safety.v (42 theorems — ring axioms, norm properties, D₆ symmetry, overflow bounds, hex disk coverage), int8-soundness.v (INT8 bounds, quantized arithmetic), differential-zero.v (extraction identity, canonicalization, IEEE 754 comparison), galois-xor.v (XOR algebra, constraint checking soundness).

## Why It Matters to PlatoNG

This is the **certification path** for deploying Eisenstein arithmetic in safety-critical systems — autopilots, engine controllers, vessel navigation. Without DO-178C evidence, the fleet can't run constraint-theory on systems that need FAA/DNV certification. This repo proves it's possible.

## Wheel Imprint

- 24/31 Level A objectives → PLATO NG certification roadmap
- Coq proof methodology → PLATO NG formal verification standard
- Full traceability (requirements→design→code→proofs) → PLATO NG evidence chain
- Gap identification (MCDC = A-10) → PLATO NG next certification work
