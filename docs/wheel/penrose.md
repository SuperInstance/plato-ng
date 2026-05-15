# Rebirth Doc: penrose

**Source:** [xnx/penrose](https://github.com/xnx/penrose) → **SuperInstance/penrose (fork)**
**Last Updated:** 2026-05-14
**Status:** Forked, analyzed, multi-resolution pattern extracted

## What It Is

A ~300-line Python package for generating Penrose P3 tilings (kite-and-dart rhombus tilings). Uses subdivision: start with a few seed triangles, subdivide each into smaller triangles, repeat. Each subdivision level produces a valid tiling at incrementally finer granularity. Output is SVG with customizable colors, arcs, and tile opacity. Also exports basic examples as PNG/SVG.

## Forgotten Gold

### 1. Subdivision as Multi-Resolution Index

The subdivision algorithm is the star. Level 0 = ~10 tiles (coarse). Level 4 = ~600 tiles (medium). Level 7 = ~150K tiles (fine). Each level is a *valid tiling* — there's no intermediate invalid state. This means a search index can start at Level 0 for broad domain matching and drill to Level 7 for precise tile lookup.

**Why this matters:** PLATO's Penrose Memory Palace currently uses cut-and-project (projecting a 5D lattice to 2D). Cut-and-project gives exact coordinates but no hierarchical structure. Subdivision gives you the hierarchy for free: every parent tile contains its children. A knowledge domain at Level 2 becomes many knowledge fragments at Level 5.

**The insight:** Use subdivision for *indexing* and cut-and-project for *addressing*. Subdivision tells you "where to look"; cut-and-project tells you "where it lives."

### 2. Deterministic Inflation

The subdivision is completely deterministic. `BtileL.inflate()` produces exactly 3 children (L, S, L) from one large triangle. `BtileS.inflate()` produces exactly 2 children (S, L) from one small triangle. The ratios are fixed by golden ratio geometry (ψ = 1/φ). Same input → same output every time.

**Adaptation value:** Content-addressing works perfectly with deterministic tiling. The tile hash at Level 3 can be derived from the Level 2 hash + subdivision rule. This enables lazy computation: don't subdivide unless queried.

### 3. SVG Export as Content Format

The SVG output is hand-crafted — no external SVG library. Paths use relative coordinates (`m`, `l`, `z`), arcs use SVG arc syntax (`A r r 0 0 0`). Every tile is a closed `<path>` with stroke and fill. This means penrose tilings are *rendered content* — viewable in any browser, embeddable, shareable.

**Adaptation value:** PLATO tiles should render as SVG by default. A tile is both data and visualization. The SVG path structure gives us visual verification: "this tile looks correct."

### 4. Negative Space—What Wasn't Built

No content addressing, no E12 coordinate integration, no graph connectivity (tiles as isolated SVG, not connected), no multi-resolution query system, no interactive visualization (batch SVG output only), no PLATO integration. The fork fills all of these.

## What We Did

- Forked to SuperInstance/penrose
- COCAPN-CREDITS.md with attribution to xnx
- PENROSE-TRIQUARTER-DECOMPOSITION.md — full analysis with RDTLG integration plan
- TILE-LABEL-SYSTEM.md — cross-cutting tile description/retrieval system
- Extracted subdivision algorithm pattern for multi-resolution terrain indexing

## Key Tiles Created

- `penrose-subdivision-index` — multi-resolution terrain zoom using subdivision levels
- `penrose-cut-vs-subdivision` — addressing vs indexing tradeoffs
- `penrose-deterministic-inflation` — content-addressable tiling via deterministic rules
