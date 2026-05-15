# Repo #100: cuda-constraint-engine

**Tagline:** GPU constraint checking at over a billion constraints/second.

**Cloned from:** `SuperInstance/cuda-constraint-engine` (May 9, 2026)

## What It Is

A developer-facing CUDA library for checking massive batches of constraints on NVIDIA GPUs. Multi-precision (INT8/INT16/INT32/FP32/FP64), Eisenstein integer support, async streams, CUDA graphs, and a zero-dep Python wrapper. Built on the kernel primitives from `constraint-gpu-kernels` and adds a clean C API with memory pooling, stream management, and statistics tracking.

## Key Components

- **`include/constraint_engine.h`** — Public C API: `ce_create`, `ce_check_*`, `ce_stream_*`, `ce_result_*`
- **`src/constraint_engine.cu`** — Core engine with memory pool, stream pool, CUDA graph capture
- **`src/kernels.cu`** — Multi-precision constraint kernels (INT8/INT16/INT32/FP32/FP64)
- **`python/constraint_engine.py`** — ctypes wrapper (zero deps)
- **`examples/`** — quickstart, batch_check, stream_pipeline, hot_swap, eisenstein_narrows

## Why It Matters

This is the **production API** for constraint checking. While `constraint-gpu-kernels` has raw CUDA kernel primitives, this engine wraps them in a reusable, tested, documented library with memory safety, stream pipelining, and Python bindings. Any application that needs to verify constraints at scale — PLATO runtime, certification tooling, constraint-aware compilers — uses this as the GPU backend.

## Place in the Fleet

- Depends on: kernel research from `constraint-gpu-kernels`, precision insights from `drift-analyzer`
- Used by: `plato-runtime`, fleet certification pipelines
- Python wrapper links to: fleet tooling, experiment notebooks, CI

## Rebirth

Needs: MPS backend (Apple Silicon), CUDA graphs optimization for repeated sets, Vulkan compute backend for cross-vendor, and WASM compile target for browser-based constraint verification.
