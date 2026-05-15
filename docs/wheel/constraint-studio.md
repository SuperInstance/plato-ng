# Repo #98: constraint-studio

**Tagline:** Studio visualization for constraint theory — see your constraints, watch them break.

**Cloned from:** `SuperInstance/constraint-studio` (May 9, 2026)

## What It Is

A zero-dependency, single-file HTML/CSS/JS web dashboard for visualizing constraint theory concepts. No build step, no npm, just open `index.html`. Four interactive tabs: Hex Grid View (Eisenstein lattice), Timeline View (violation Gantt), Drift Analysis (The Narrows boat race), and Benchmark Dashboard (live GPU numbers).

## Key Components

- **`index.html`** — Entire application in one file. Pure frontend, no server needed
- **`examples/`** — JSON constraint sets (`eisenstein.json`, `narrows.json`)

## Why It Matters

Constraint theory is deeply visual — hexagonal lattices, drift curves, violation timelines. constraint-studio makes the math explorable without installing CUDA, a compiler, or any toolchain. It's the fleet's window into constraint internals. The Benchmark Dashboard tab quotes real numbers from `constraint-bench-suite` and `constraint-gpu-kernels`, serving as a living documentation page.

## Place in the Fleet

- Frontend companion to: `constraint-bench-suite`, `constraint-gpu-kernels`, `drift-analyzer`
- Educational: new contributors can grok Eisenstein integers by interacting with the hex grid
- Documentation: the drift analysis tab makes The Narrows metaphor tangible

## Rebirth

Should add: live WebSocket connection to `plato-runtime` for real-time constraint monitoring, import/export to PLATO tiles, CUDA kernel launch visualization, and embeddable widget mode for iframe integration in wiki pages.
