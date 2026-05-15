# 📊 Field Visualizer (Index 125)

> *The field between tiles, made visible.*

## Original Concept

A zero-dep Python HTTP server (port 4063) that visualizes the continuous knowledge field between PLATO tiles. Renders a force-directed 2D graph of tiles with edges weighted by cosine similarity. Color-codes by domain, scales nodes by confidence. Shows gradient arrows and topology metrics (V, E, C, β₁). Uses 22 sample PLATO tiles covering protocol, storage, ML, fleet, networking, security, and philosophy.

## Forgotten Gold

**Immediate visual feedback.** Unlike the CLI-only tools (plato-watch, negative-space-interpolator), this gives a browser view of what the constraint field looks like. The gradient arrows showing "direction of fastest knowledge change" are uniquely useful for diagnosing field topology issues. The force-directed layout reveals clusters that the math alone might miss.

## PLATO Connection

Precursor to penrose-memory-palace's field visualization. The force-directed layout is simpler than penrose's P3 tiling but more accessible. The sample tiles match the domain structure of PLATO-ng's rooms. Should be merged into penrose-memory-palace or plato-studio.

## Revival Proposal

Merge into penrose-memory-palace as an alternative layout mode. The gradient visualization is unique and should be preserved. The domain-colored cluster view is useful for room layout planning.
