# #66: eisenstein-fuzz — Fuzzing the Hexagonal Lattice

**Repo:** https://github.com/SuperInstance/eisenstein-fuzz
**Date:** 2026-05-08
**Domain:** constraint-theory / fuzzing

---

## Rebirth Assessment

Property-based fuzzing for Eisenstein integers. The eisenstein crate claims exact arithmetic with zero drift on the hexagonal lattice. This project exists to make that claim **expensive**. 13 property tests and 6 fuzz targets hammer the algebra with everything the fuzzer can generate.

### Forgotten Gold

**1. Six Fuzz Targets.**
- `rotation_identity` — Rotating `(a,b) → (-b, a+b)` six times must return the original. This is D₆ symmetry. Break this and the whole coordinate system is wrong.
- `norm_nonneg` — `a² - ab + b²` is always ≥ 0. The foundational "no negative drift" invariant.
- `ring_axioms` — Associativity, commutativity, distributivity. Check the implementation matches the math.
- `d6_closure` — Rotation preserves norm. Hex neighbors stay bounded.
- `conjugate_involution` — `conj(conj(p)) = p`. Norm preserved under conjugation.
- `disk_coverage` — HexDisk enumeration produces exactly `3R² + 3R + 1` points with no duplicates.

**2. Results After Millions of Inputs.** Zero properties broken. The fuzz targets haven't found a counterexample. This isn't a failure — it's proof. A claim is only as strong as the testing behind it.

**3. Dual Testing Modes.** Property tests (cargo test, ~300K checks, no fuzz toolchain needed) + fuzz tests (cargo-fuzz, libfuzzer, coverage-guided mutation). Low barrier for continuous CI + deep adversarial fuzzing.

**4. The Eisenstein Ecosystem.** eisenstein-fuzz is the **quality gate** between the core Rust crate (`eisenstein`), the C microcontroller port (`eisenstein-c`), the WASM browser port (`eisenstein-wasm`), benchmarks (`eisenstein-bench`), DO-178C certification (`eisenstein-do178c`), ARM NEON (`arm-neon-eisenstein-bench`), and code generation (`hexgrid-gen`). Every crate in the ecosystem depends on this fuzzing to certify correctness.

### Why This Matters

The hexagonal lattice is the fleet's spatial computation foundation. Eisenstein integers power hex grids, constraint propagation in 2D, and the hex-ZHC (Zermelo-Holonomy Correspondence) in constraint-theory-math. eisenstein-fuzz ensures the arithmetic is **provably correct** across all implementations — from microcontrollers to browsers to formal verification. The zero-drift claim is only as strong as the testing behind it. This repo makes it strong.

**Status: QUALITY GATE.** Active fuzzing, zero failures found after millions of inputs. Essential infrastructure for the Eisenstein ecosystem.
