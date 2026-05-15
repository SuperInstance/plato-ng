# #52: pythagorean48-codes — Exact Directional Encoding

**Repo:** https://github.com/SuperInstance/pythagorean48-codes
**Date:** 2026-05-06
**Domain:** constraint-theory / math

---

## Rebirth Assessment

A 48-direction compass rose where every vector lands exactly on the unit circle. No floating-point encoding. No error accumulation. Each direction is a Pythagorean triple `(x, y)` where `x² + y² = 1` exactly — integer numerators over matching denominators.

### Forgotten Gold

**1. The 48-Direction Codebook.** Draws from 6 Pythagorean triple families (3-4-5, 5-12-13, 7-24-25, 8-15-17, 9-40-41), plus cardinal axes and swapped variants. Every vector fits in 16 bits. Zero drift across unlimited composition hops.

**2. The Zero-Drift Guarantee.** Each `compose` operation produces another vector in the codebook. No rounding. No approximation. No accumulation. After 10,000 hops, the direction is exactly what it started as. This is the critical property for trust propagation and consensus routing.

**3. Fleet Usage.** Used in `fleet-coordinate` (trust topology encoding — agent trust vectors), `holonomy-consensus` (cycle detection on directed trust graphs), and `aboracle` (research note encoding with spatial indexing).

**4. Rust + Python Dual Publish.** Full Rust crate (`cargo add pythagorean48-codes`) and Python package (published to PyPI). The Rust `TrustVector` type with `from_f32`/`to_f32` round-trips exactly.

### Why This Matters

This is the fleet's **foundation for exact spatial reasoning** in multi-agent trust networks. When agents propagate trust vectors through the fleet, after 10,000 hops the direction is exactly what it started as. Float comparison would break on rounding. The Pythagorean-48 encoding makes distributed trust propagation feasible.

**Status: CORE MATH INFRASTRUCTURE.** Powers fleet-coordinate, holonomy-consensus, and aboracle. Essential for fleet-wide trust routing.
