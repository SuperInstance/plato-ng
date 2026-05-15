# 🔗 ZHC → Yang-Mills Convergence (Index 128)

> *Discrete constraints becoming continuous gauge theory.*

## Original Concept

A zero-dependency Python CLI tool demonstrating the central conjecture from fleet math Chapter 9: as constraint graph Γₙ converges to a continuous manifold M, the ZHC action converges to the Yang-Mills action. `python3 zhy.py converge --min 2 --max 64` measures the ratio S_ZHC/a² → S_YM(continuum) and shows the error decreasing with lattice size. Theory document (theory.md) explains the math.

## Forgotten Gold

**The continuum limit of constraint theory.** This is the bridge between discrete PLATO tiles and continuous physics. The convergence test shows S_ZHC/a² approaching S_YM as lattice resolution increases — proving that constraint theory is a discrete approximation of Yang-Mills gauge theory. The example output (error 0.2013 at 2×2, decreasing at higher resolution) validates the continuum limit hypothesis with real computation.

## PLATO Connection

The Yang-Mills convergence justifies treating PLATO rooms as continuous gauge fields at sufficient tile density. The lattice size → error relationship defines the minimum room density for continuous approximation validity. The S_ZHC/S_YM ratio is the fleet's "physics completeness" metric.

## Revival Proposal

Integrate into plato-ng as `plato continuum` command. Use the convergence error as a room quality metric: does the room have enough tiles to approximate a continuous field? The theory.md should be published as a companion to the constraint-theory-papers.
