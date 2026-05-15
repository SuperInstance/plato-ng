# fleet-constraint-kernel — GPU Fleet Constraint Evaluator

**Repo #81 · May 8, 2026**

## What It Is

A sonar beamformer architecture repurposed for fleet-wide constraint checking. Evaluates N devices × M constraints in parallel using the same delay-and-sum pattern used in underwater sonar beamforming. One block per device, shared memory caches constraint parameters, threads evaluate constraints cooperatively. Achieves 13M evaluations/second on an RTX 4050 with 8 devices × 23 constraints.

## Fleet Relevance

When the fleet grows past a handful of nodes, sequential constraint checking becomes the bottleneck. This kernel parallelizes the entire N×M evaluation space — N device states, M constraint formulas — as a single CUDA grid. The beamformer mapping is exact: hydrophones → devices, beams → constraints, shared delay table → shared constraint cache, delay-and-sum → evaluate-and-reduce, atomic accumulator → atomic safety score.

## Architecture

`fleet_constraint_kernel.cu` implements the GPU kernel with Eisenstein beam indexing, per-thread constraint evaluation, and cooperative warp-level reductions. `fleet_constraint.h` defines device state structs, constraint types (joint limits, workspace bounds, collision, temporal), and the Eisenstein beam map for hex-lattice indexing. A test harness validates correctness at depth.

## Why It Matters

Constraints are not optional in a safety-critical fleet. But evaluating them in sequence for every device at every tick is computationally expensive. This kernel makes constraint checking cheaper than not checking — the GPU idle tax is greater than the evaluation cost. Composable with snap-lut (FPGA side), eisenstein-cuda (constraint math), and physics-clock (temporal inference).
