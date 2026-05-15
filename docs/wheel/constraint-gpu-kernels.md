# Repo #101: constraint-gpu-kernels

**Tagline:** 341 billion constraints per second. Differential-zero guaranteed.

**Cloned from:** `SuperInstance/constraint-gpu-kernels` (May 9, 2026)

## What It Is

Production CUDA kernels for constraint theory operations — Eisenstein norm computation, constraint checking, drift simulation, violation analysis, and Eisenstein integer arithmetic. Optimized for RTX 4050 (sm\_86), CUDA 11.5+. The kernels are the engine under the hood of `cuda-constraint-engine`, achieving 341B constraints/sec peak throughput on Tensor Cores.

## Key Components

- **`include/ct_gpu.h`** — Public API: `ct_norm_*`, `ct_check_*`, `ct_drift_*`, `ct_e12_*`, `ct_gpu_*` utility functions
- **`src/`** — Kernel implementations with warp-shuffle reduction, SOA memory layout, 256-thread blocks
- **`bench/`** — Performance benchmarks (norm, check, drift, Eisenstein multiply/rotate)
- **`examples/`** — `quickstart.cu`, `narrows_gpu.cu`
- **`test/`** — Differential test suite: `test_all` verifies 10M elements with zero mismatches
- Precision guide: INT8/INT16 promote to INT32, INT32 to INT64 to prevent overflow

## Why It Matters

These are the **fastest constraint-checking kernels in the fleet**. 341B constraints/sec on a laptop GPU. The architecture (1 element/thread for norm, 8 elements/thread for disk packed, `__shfl_down_sync` reduction) is the reference design that every future kernel variant will be measured against. The differential test suite (10M elements, zero mismatches) proves correctness across precision boundaries.

## Place in the Fleet

- Foundation for: `cuda-constraint-engine` (higher-level API wrapping these kernels)
- Benchmarked by: `constraint-bench-suite` (cross-referenced numbers)
- Visualized in: `constraint-studio` Benchmark Dashboard
- Precision verified by: `drift-analyzer`

## Rebirth

Should add: Hopper/Blackwell architecture support, multi-GPU distributed kernels, integration with PLATO runtime for self-tuning kernel selection, and formal verification of kernel correctness against the FLUX ISA specification.
