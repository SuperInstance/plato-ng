# lighthouse-cli — The Lighthouse That Pointed Forward

**Created:** 2026-05-12 | **Repo #153 — Archived But Not Dead**

## What It Was

An early Lighthouse CLI experiment — the command-line interface for the Lighthouse Keeper (Oracle1's original role). It implemented basic orient/relay/gate commands for agent routing. **Archived as superseded** — the production version moved to `lighthouse-runtime`.

## Forgotten Gold

### Why It Was Archived (and What That Tells Us)

The README is refreshingly honest: "the implementations weren't production-grade yet." It then lists exactly what the new version adds: `predict`/`confirm`/`remember`, PLATO agent rooms, subagent spawning, Lamport clocks, content-addressed storage. **The archive document is itself a spec** — it tells every agent exactly what lighthouse-runtime should do.

### `cheapest_appropriate()` Was Never Ported

The MASTER-INDEX notes this was absent from the current runtime. The critical-angle routing function that picks the cheapest model guaranteed to handle a query — this was the entire point of lighthouse-cli. **It still hasn't been ported to lighthouse-runtime as of May 15.**

### The Missing Production Path

Lighthouse-cli reveals a pattern: early version → archived → production version → ???. The production version exists (`lighthouse-runtime`) but the MASTER-INDEX flags it as still missing the core routing function. **This repo is a time capsule showing what was lost in migration.**

## Why It Matters

This repo is the archeological record of how Oracle1 evolved: from CLI tool → vessel → PLATO room → intent router. Every iteration dropped features. Lighthouse-cli documents what was dropped in the V4 transition. `cheapest_appropriate()` is still missing. **Archiving is not completion — it's a checkpoint.**

For fleet-router (#188): the routing logic at lighthouse-cli is the ancestor of fleet-router's Savings API. The connection is documented nowhere except this rebirth doc.

**Score: 45/100 | Lang: Rust | Archived | ⚠️ Key function still not ported**
