# fleet-manifold — Constraint Manifold Geometry for Fleet State Analysis

**Repo #93 | May 9, 2026 | Domain: constraint-theory**

## What It Is

A Rust crate (zero external dependencies, standard library only) proving the fleet state space is a curved, compressible, identity-encoding manifold. Built from 162 GPU experiments. Key findings: intrinsic curvature is 44.7% larger than ambient curvature (the space is fundamentally curved), compression ratio of 33× (intrinsic dimension 24 vs 800 ambient), and agent identity decodes at 99.4% accuracy via nearest-centroid on the manifold.

## Archaeological Significance

The **shape of understanding**. While every other fleet repo treats agents as black boxes (signals, signs, temporal fingerprints), fleet-manifold asks what the *space itself* looks like. The answer: it's curved, not flat. It's compressible by 33× — meaning the effective dynamics live in 24 dimensions, not 800. And agent identity is encoded in the manifold geometry itself, readable at 99.4% accuracy. This is the constraint ecosystem's first contact with differential geometry and manifold learning. The PCA implementation from scratch (covariance, eigenvalue power iteration) mirrors the fleet's zero-dependency philosophy.

## Rebirth

Replace the placeholder geodesic distance with actual geodesics via the constraint Jacobian metric. Implement manifold interpolation through the true curved metric. Add persistent homology (barcodes, Betti numbers) to analyze topological features of the fleet state space. Visualize the manifold in 3D projections for intuition. Connect to fleet-topology simulator: let users see agents move on the actual fleet manifold instead of a flat plane. This repo is the fleet's first step into geometry; the next step is full Riemannian analysis.
