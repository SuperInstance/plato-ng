# ◻️ Negative-Space Interpolator (Index 123)

> *What the tiles don't say.*

## Original Concept

A practical tool for continuous field theory applied to PLATO knowledge tiles. TF-IDF embedding → 2D SVD reduction → RBF interpolation (Gaussian kernel, adaptive σ) → Delaunay topology → Voronoi gap analysis. Computes the continuous knowledge field between discrete PLATO tiles, finds gaps (weighted Voronoi area × distance), and tracks emergence precursors via β₁/(V−2) ratio.

## Forgotten Gold

**Shadowgap, implemented.** The "gaps" command finds knowledge gaps by computing Voronoi cells weighted by tile density — smaller Voronoi areas near dense clusters, larger Voronoi areas in sparse regions. This is the operationalized version of the shadowgap concept from casting-call. The emergence tracking (β₁/(V−2) ratio) is the same math as plato-watch but applied to continuous fields, not discrete graphs.

## PLATO Connection

The shadowgap engine for PLATO rooms. The `gaps --top 5` command identifies exactly which knowledge domains are underpopulated — the same information the Expert Rooms use to steer research. The `watch` command tracks field topology changes in real time.

## Revival Proposal

Integrate into plato-ng as `plato gaps` command. The gap output (Voronoi-weighted missing domains) should feed the Expert Room research directives. The watch mode should feed the emergence detection pipeline. Publish as a standalone pip package.
