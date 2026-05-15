# fleet-bridge — Sign-Pattern Broadcast for Fleet Federation

**Repo #92 | May 9, 2026 | Domain: agent-coordination**

## What It Is

A Rust crate implementing the "1-bit miracle": two fleets synchronize by broadcasting only the *sign* of each agent's mean state — +1 or -1, a single bit per agent. No full state vectors, no high-dimensional exchange. Achieves measurable cross-fleet correlation with zero bandwidth waste. Key empirical discoveries: alignment is indestructible (restores in 8 steps after 10× perturbation), pruning 8→4 agents yields 9% correlation gain, phase transition from 0 to 0.912 all-or-nothing, and same-question agents show 1.05× stronger correlation.

## Archaeological Significance

The **federation primitive**. Every other fleet repo assumes a single fleet. fleet-bridge asks: what happens when fleets meet? The discovery that a single bit per agent carries enough information for synchronization is profound — it means fleet coordination scales with O(N) bits instead of O(N×d) floats. The empirical findings (alignment indestructibility, pruning creating correlation, phase transitions) suggest deep physics: constraint-coupled agent systems exhibit emergent synchronization reminiscent of spin systems and Kuramoto oscillators. The 24+ tests document real experimental phenomena, not just interface behavior.

## Rebuild

Extend to multi-fleet federation (beyond two fleets — a topology of bridges). Add adaptive coupling: let bridge strength self-tune based on correlation health. Investigate the phase transition analytically — is it a true critical phenomenon or a finite-size effect? Compare against theoretical Kuramoto synchronization bounds. Write the companion paper: "1-Bit Synchronization in Constraint-Coupled Fleets." If the phase transition holds at scale, it's a publishable result.
