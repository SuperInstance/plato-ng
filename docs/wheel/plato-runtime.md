# Repo #102: plato-runtime

**Tagline:** Self-discovering compute runtime — tiny core, grows to fill resources.

**Cloned from:** `SuperInstance/plato-runtime` (May 9, 2026)

## What It Is

A self-discovering, self-optimizing compute runtime written in Rust. It discovers hardware (AVX-512 capabilities, CUDA GPU, memory hierarchy), profiles it, and schedules work optimally — then uses spare cycles to improve itself. Architecture: Discovery Engine → Profiler → Adaptive Priority Scheduler → Resource Registry → Work Stealing Pool → Idle Harvester.

## Key Components

- **`src/`** — Rust implementation with six modules: discovery, profiler, scheduler, resource registry, work stealing pool, idle harvester
- **`tests/`** — Integration tests covering discovery output parsing, profiler benchmarks
- CLI commands: `discover`, `profile`, `benchmark`, `optimize`, `monitor`, `idle-harvest`

## Why It Matters

plato-runtime is the **operating system for constraint-theory workloads**. It doesn't just run code — it discovers what hardware is available, measures its capability, schedules work to the optimal backend (AVX-512, CUDA, or scalar), and continuously optimizes its own configuration. The Idle Harvester transitions smoothly between active (20% resources) and idle (80% resources) modes, doing background work (kernel precompilation, PLATO tile processing) when the system is otherwise unused.

## Place in the Fleet

- Orchstrates: `constraint-gpu-kernels`, `cuda-constraint-engine` as compute backends
- Interacts with: PLATO knowledge store (tile processing during idle)
- Monitored by: `plato-studio` (dashboard)
- Referenced profiles by: `superinstance-wiki`

## Rebirth

Should add: distributed runtime (multi-node work stealing), WASM backend for edge compute, thermal-aware scheduling (throttle prediction), and a PLATO-native task description format so any tile can be executed by the runtime.
