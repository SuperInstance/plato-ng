# 🔄 RG Flow (Index 129)

> *The continuous limit from the other direction.*

## Original Concept

A zero-dependency Python tool demonstrating Renormalization Group flow for constraint graphs. Shows how a constraint graph's topology changes as you coarse-grain it (merging nearby nodes, averaging edge weights). Supports random geometric graphs, 2D lattices, and Watts-Strogatz small-world networks. Measures β₁, Laman rigidity, and holonomy at each RG step, tracking how they flow toward fixed points.

## Forgotten Gold

**The inverse of ZHC→Yang-Mills.** While zhc-yang-mills shows discrete constraints converging to continuous Yang-Mills at finer granularity, RG-flow shows the opposite: what constraints look like at coarser resolutions. The "RG fixed point" is the continuous limit from above. This duality is the fleet's most profound mathematical insight: the continuous description of constraints exists at both ends of the scale.

## PLATO Connection

Directly maps to the ZHC→Yang-Mills duality studied in zhc-chain and zhc-consensus. The RG fixed point for PLATO rooms would be the large-sample limit of question-answer density — the point where discrete tiles approximate a continuous knowledge field. The β₁ measurement at each RG step gives the "importance" of each knowledge scale.

## Revival Proposal

Integrate into plato-ng as `plato rg-flow` command. The coarse-graining levels reveal which knowledge is fundamental (persists across scales) and which is noise (washes out). Use to determine PLATO room capacity: at what scale does β₁ stabilize?
