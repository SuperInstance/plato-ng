# 📐 Eisenstein vs ℤ² (Index 130)

> *Proof, not claim. Data, not theory.*

## Original Concept

A rigorous benchmark comparing Eisenstein integer (hexagonal/A₂) lattice snapping against plain ℤ² (square) lattice for 2D constraint resolution. Closes the adversarial gap: Eisenstein is provably densest packing in 2D per Thue's theorem. Hexagonal Voronoi cell area = 0.866 vs 1.0 for ℤ². Covering radius 0.577 vs 0.707.

## Forgotten Gold

**Adversarial gap closure.** This is a model of how the fleet should work: a claim was made, a skeptic called it out, and a benchmark was built to prove it with data — not argument. The results.json + results.md pattern (raw data + analysis) is the ideal fleet publication format. The benchmark covers snap error, packing density, recovery rate, and error distribution.

## PLATO Connection

The benchmark methodology is the template for all PLATO constraint engine validation. The Eisenstein superiority proof is baked into fleet-math and constraint-theory-core but this repo proves it on real hardware. The "adversarial gap" process is the PLATO expert room review pattern.

## Revival Proposal

Integrate into the constraint engine CI pipeline as an adversarial gate. Every constraint engine change should pass the Eisenstein-vs-Z² benchmark. The benchmark framework (raw data + analysis.md) should become the standard fleet measurement format.
