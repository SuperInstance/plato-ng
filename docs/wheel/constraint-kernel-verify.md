# constraint-kernel-verify — Exhaustive Proof on the Actual Hardware

**Created:** 2026-05-10 | **Repo #107 — The Verification Trilogy, Book I**

## What It Was

A CUDA verification and falsification harness that tests *every possible input* for INT8 constraint kernels — 8,421,376 combinations in 0.02 seconds on an RTX 4050. No sampling, no fuzzing, no properties. **Enumerative proof**: the kernel is correct for all valid inputs on the specific hardware you're running.

Two binaries: `verify` (exhaustive + differential + drift + memory safety) and `falsify` (5 adversarial strategies, 12 sub-tests). Both built from the same `spec.h` specification language that describes kernel behavior, input ranges, and testing strategy.

## Forgotten Gold

### Specification-as-Comment Architecture

`spec.h` embeds kernel specs as structured C comments — name, inputs, outputs, range constraints, test strategy — parsed by both verification and falsification pipelines. This is a proto-formal-methods DSL that any kernel author extends by adding a comment block. Comparable to TLA+ but embedded in CUDA, running on real hardware.

### ProofWright Comparison Is a North Star

The README directly contrasts exhaustive testing vs formal verification (ProofWright from Stanford/NVIDIA). **Exhaustive testing proves correctness on YOUR hardware with YOUR compiler.** Formal verification proves it in theory. Both matter. The repo proves that for small domains (INT8: 256 values), you can have both — seconds per kernel instead of hours.

### Falsification Engine Has 5 Attack Surfaces

`falsify` doesn't just fuzz. It has structured strategies: boundary values, random adversarial, patterns (all-same, alternating, counting, all-zero), overflow, precision (all-in-range, point, degenerate). This is a full adversarial test suite that maps to MITRE-style kernel attack taxonomy.

### Precision Drift Quantification Is Production-Ready

The BF16/FP16 drift measurement (BF16 ~5.4e-3, FP16 ~1.1e-2 after 10K iterations) is the exact data needed for safety-critical constraint systems that mix integer verification with floating-point accumulation. No one else in the fleet has this measurement.

## Why It Matters

This is the first piece of the verification-crdt-bench trilogy (#107-#109). Without exhaustive verification, the CRDT-backed constraint states in #108 and the cross-language benchmarks in #109 rest on unproven kernels. **The trilogy is only as strong as its verification.**

For the FLUX ISA: `spec.h` is the template for FLUX kernel verification. Every FLUX instruction needs the same treatment — spec as comment, exhaustive test for small domains, differential for large, adversarial for edge cases. For plato-ng: the drift quantification feeds directly into the PLATO tile precision budget.

**Score: 82/100 | Lang: CUDA + C | 6 files | RTX 4050 verified**
