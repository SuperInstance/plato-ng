# Repo #97: constraint-bench-suite

**Tagline:** Real-silicon benchmarks for Eisenstein integer constraint checking across CPU and GPU.

**Cloned from:** `SuperInstance/constraint-bench-suite` (May 9, 2026)

## What It Is

A C/CUDA benchmark suite measuring Eisenstein integer constraint checking throughput across every relevant precision and hardware acceleration path. Tested on AMD Ryzen AI 9 HX 370 (Zen 5, AVX-512) + NVIDIA RTX 4050 Laptop (Ada Lovelace).

## Key Results

- **CPU (Zen 5):** FP64 is the fastest precision — all precisions cluster at ~4.7–5.0 G op/s. Precision is free.
- **GPU (RTX 4050):** Baseline INT8 hits 23.3B constraints/s, Tensor Core INT8 reaches 47.2B (2.0x via WMMA)
- **Scaling:** 16 threads peak at 10.9B tri/s (46% efficiency), 24 threads regresses (SMT penalty)
- **The Narrows (CUDA):** BF16 sinks first (~8 iterations), FP32 at ~28, FP64 never

## Why It Matters

This suite empirically proves that **FP64 is the workhorse precision** for constraint theory. The tables in this repo (precision vs throughput, precision vs drift, scaling vs threads) are the raw evidence behind the fleet's architectural decisions. Every figure cited in design docs comes from these microbenchmarks.

## Place in the Fleet

- Feeds into: `constraint-gpu-kernels` (optimization targets), `cuda-constraint-engine` (API design)
- Referenced by: `plato-runtime` (profiling module), `constraint-studio` (benchmark dashboard)
- The benchmark results are THE numbers — everything else quotes this repo

## Rebirth

Should expand to multi-GPU (NVLink scaling), AMD ROCm, Apple Metal backends, and automatic bottleneck detection that suggests which kernel variant to use based on hardware profile.
