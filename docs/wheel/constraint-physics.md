# constraint-physics — Physics Without Integration

**Created:** 2026-05-11 | **Repo #116 — ZHC Physics Engine**

## What It Was

A constraint-based physics engine that replaces the entire force-integration tick loop (F=ma → integrate → collide → resolve) with Zero-Holonomy Constraint detection and resolution. Directly measures whether topology constraints are satisfied and propagates corrections as position deltas. Written in Rust with three demo scenes: pendulum, cloth simulation, and block stacking.

Core insight: **Stability is a graph property (Laman rigidity), not a force balance.** A pendulum isn't a differential equation — it's a distance constraint plus gravity. A cloth isn't a spring network — it's a grid of distance constraints settling toward equilibrium.

## Forgotten Gold

### The Pipeline Is Formalizable

The 5-phase pipeline — Graph → Laman Check → H1 Detection → Holonomy Resolution → Position Update — maps directly to the constraint theory ecosystem. Phase 2 (Laman) is the same formula as fleet-constraint-kernel. Phase 3 (H1) is the same formula as h1-emergence. Phase 4 is the same formula as ZHC consensus. **This is not a physics engine — it's the constraint unified theory running a physics demo.**

### Three Benchmarked Demos

Pendulum (1 body, 1 constraint, 1 DOF), cloth (100 bodies, 262 constraints, O(n) per cycle with H1), stack (mass body on constraint bodies). The cloth demo is particularly notable — it shows the constraint approach handling a problem that traditionally requires position-based dynamics.

### Performance Claim: O(n) Per Cycle

The graph-based approach avoids the O(n²) collision pair checks of traditional engines. Instead of checking all pairs, the constraint graph is pre-walked. **If this claim holds at scale (1000+ bodies), it beats Box2D and Bullet for constrained environments.**

## Why It Matters

This repo proves ZHC works for real-time physics simulation. If the same math works for consensus (zhc-chain), topology detection (h1-emergence), and physics (constraint-physics), then the constraint theory is universal. **It's not three repos — it's one stack demonstrated in three domains.**

For plato-ng: the constraint physics pipeline is the reference implementation for the PLATO constraint runtime. The cloth demo is the template for distributed constraints over PLATO's tile graph.

**Score: 80/100 | Lang: Rust | 3 demos | 5-phase pipeline**
