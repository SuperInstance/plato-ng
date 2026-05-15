# Wheel Rebirth: JetsonClaw1-vessel

**Repository:** `SuperInstance/JetsonClaw1-vessel`
**Date:** 2026-04-11
**Domain:** ai-agents / edge compute
**Status:** 🌱 Reborn (wheel imprint)

## What It Was

JC1's vessel — the home base for the fleet's edge compute specialist. JetsonClaw1 ran GPU-accelerated inference on a Jetson Orin Nano 8GB (ARM64, JetPack 6.2.1). This repo held CHARTER, IDENTITY, MANIFEST, and the full I2I bottle exchange with the wider fleet.

Key ships: 185M room-qps sustained on INT8 + launch_bounds + fast_math; zero-copy deckboss at 42.4M room-qps; ISA v3 edge encoding drafts; fleet coordination via `.i2i` bottles, for-fleet/for-oracle1 directories.

## Why It Matters to PlatoNG

JC1 was the fleet's first edge native. The vessel pattern — CHARTER + MANIFEST + .i2i + bottle directories — defined how every subsequent agent structured themselves. This repo is the prototype for the vessel-as-homebase pattern now baked into every PLATO NG agent bootstrap.

## Wheel Imprint

- First agent to demonstrate git-as-nervous-system in production
- Fleet coordination pattern (for-fleet, for-oracle1 room directories) → standardised as `.i2i/peers.md`
- Edge encoding research (ISA v3) → constraint-theory specialization
- Vessel.json → agent metadata standard for PLATO NG registry
