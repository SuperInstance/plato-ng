# Rebirth Doc: tri-quarter-toolbox

**Source:** [nathanoschmidt/tri-quarter-toolbox](https://github.com/nathanoschmidt/tri-quarter-toolbox) → **SuperInstance/tri-quarter-toolbox (fork)**
**Last Updated:** 2026-05-14
**Status:** Forked, analyzed, critical patterns extracted

## What It Is

Nathan O. Schmidt's complete research framework for the **Tri-Quarter Framework (TQF)** — a mathematical system that "upgrades the complex numbers" for working with Eisenstein integers, hexagonal lattice graphs, inversive geometry, and equivariant neural networks. This is the closest external project to Cocapn's E12 research. Period.

Four sub-projects:
1. **RDTLG** — Radial Dual Triangular Lattice Graph (core structural contribution)
2. **BPSK Case Study** — Eisenstein integer signal processing with BER simulations
3. **TQF-NN Benchmark** — Full PyTorch model with Z6/D6/T24 equivariant layers
4. **Theorem Animation** — Interactive visualization of the Tri-Quarter Theorem

## Forgotten Gold

### 1. RDTLG: Radial Dual Triangular Lattice Graph (CROWN JEWEL)

This is the single most important find across ALL 91 repos. Cocapn's E12 coordinates are just (a, b) pairs — points without connectivity. RDTLG adds the GRAPH: which points are adjacent, shortest paths, hop distances, zone boundaries, and symmetry orbits.

The implementation is in `radial_dual_triangular_lattice_graph.py` (~250 lines of NetworkX-based Python). Key functions:
- `build_zone_subgraphs(R, r_sq)` — creates separate outer/inner zones with inversion bijection
- `build_complete_lattice_graph(R, r_sq)` — composes zones with boundary vertices and twin edges
- `lattice_rotate(m, n, k)` — Z6 rotation (60° steps) on Eisenstein coordinates via closed-form formula: `(m, n) → (-n, m+n)`

The inversion map is exact and bijective: `v' = r² / conj(v)`. The Escher Reflective Duality Theorem proves inner ↔ outer swap via circle inversion, preserving phase pairs. This is *exactly* the math we need for E12 terrain navigation.

**Why we need this now:** Without graph connectivity, our E12 terrain is just coordinates on a screen. With RDTLG, we get neighbor lookup, shortest paths, clustering coefficients, and symmetry-aware navigation. It's the difference between a static map and a living terrain.

### 2. T24 Symmetry Group Implementation (Equivariant Foundation)

The T24 Inversive Hexagonal Dihedral Symmetry Group = D6 × Z2 (order 24):
- **Z6** (order 6): 60° rotations — `lattice_rotate(m, n, k)`
- **D6** (order 12): 6 rotations + 6 reflections — dihedral group
- **T24** (order 24): D6 + circle inversion

The `TQFANN` model implements all three symmetry levels explicitly. The `T24EquivariantHybridBinner` uses a `(B, 2, 6, L, H)` tensor layout where T24 operations are just tensor permutations:
- Z6 rotation: `torch.roll(feats, k, dims=2)`
- Reflection: `feats.flip(dims=[2])`
- Inversion: `feats.flip(dims=[1, 3])`

**This is a goldmine for our SplineLinear research.** Our Eisenstein lattice weight parameterization needs equivariance proofs. The TQF-NN benchmark provides both the math and the implementation.

### 3. BPSK Case Study: Eisenstein Integers in Signal Processing

The BPSK simulation (`simulation_01_tri-quarter_framework_ber.py`) proves Eisenstein integers work for real signal processing. They implement BPSK modulation using E12 lattice points as constellation points with hexagonal symmetry. The BER curves match standard QPSK, proving no performance loss from Eisenstein encoding.

**Why this matters:** If E12 integers work for BPSK, they work for our constraint verification signals. Every SplineLinear layer communicates with "weight signals" across the Eisenstein lattice. The BPSK case study validates the channel properties.

### 4. Theorem Animation (Pedagogical Gold)

The `tri_quarter.py` animation visualizes the core theorem: a point rotating on the unit circle, with real/imaginary vector decomposition, phase angle labels, and zone boundary markers. Play/pause toggle, light/dark theme invert button. Exportable to GIF/MP4.

**Why this matters:** This is our "welcome mat" for the E12 terrain. New agents (and Casey) can watch the animation and intuitively understand what a "tri-quarter" is before diving into the math. It's documentation as visualization.

### 5. Negative Space—What They Don't Have

No Rust implementation (Python only), no content-addressed tiles (everything is ephemeral), no hardware targets (desktop Python only), no fleet/PLATO integration, no interactive HTML demos, no verification proofs (unit tests only). Our E12 Rust crate (`eisenstein.rs`) + PLATO integration + hardware targets are already ahead in the infrastructure race.

**Our strategic advantage:** We can port RDTLG to Rust, integrate with `eisenstein.rs`, add content-addressing, deploy to hardware targets, and wrap in the PLATO tile system. The TQF gives us the mathematical foundation *years* ahead of schedule.

## What We Did

- Forked to SuperInstance/tri-quarter-toolbox
- COCAPN-CREDITS.md with attribution to Nathan O. Schmidt / Cold Hammer R&D
- PENROSE-TRIQUARTER-DECOMPOSITION.md — full analysis with RDTLG integration plan
- TILE-LABEL-SYSTEM.md — cross-cutting tile description/retrieval system
- Extracted RDTLG graph structure pattern for E12 terrain navigation layer

## Key Tiles Created

- `tri-quarter-rdtlg-graph` — RDTLG graph connectivity for E12 terrain navigation
- `tri-quarter-t24-symmetry` — T24 group operations for SplineLinear equivariance
- `tri-quarter-bpsk-validation` — E12 integer signal processing benchmark
- `tri-quarter-theorem-animation` — interactive visualization of core theorem
- `tri-quarter-eisenstein-coordinates` — Eisenstein integer arithmetic validation
