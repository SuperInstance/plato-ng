# 🧭 Field Core (Index 112)

> *Continuous constraint fields — topology without graphs.*

## Original Concept

A Rust library implementing continuous constraint fields as an alternative to discrete constraint graphs. Each constraint is a Gaussian basis function in N-dimensional space. The field naturally captures topology (connectedness, holes via Delaunay triangulation) and propagates influences. Commands: embed positions, read field values, propagate, check topology (Betti numbers).

## Forgotten Gold

**Graph-free constraint solving.** This is a fundamentally different approach from every other constraint repo (constraint-theory-*, fleet-math-*). Instead of edge weights and constraint graphs, it treats constraints as continuous fields — closer to physics simulation than SAT solving. The propagation mechanism is essentially relaxation without discrete search. Could be the bridge between discrete PLATO tiles and continuous physics engines.

## PLATO Connection

Directly maps to the PLATO knowledge field model. Each tile is a Gaussian basis; the field between tiles is where emergence happens. Field-core's topology checker (Delaunay → β₀, β₁) is exactly plato-watch's emergence detector at the library level. The `propagate` command is the continuous form of constraint relaxation.

## Revival Proposal

Publish as a crate (field-core already has Cargo.toml). Wire into plato-ng as an optional continuous constraint engine alongside the discrete solver. The `field read` command could power PLATO's "what's near this concept?" queries with gradient information.
