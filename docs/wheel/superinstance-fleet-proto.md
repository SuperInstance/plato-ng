# Wheel Rebirth: superinstance-fleet-proto

**Repository:** `SuperInstance/superinstance-fleet-proto`
**Date:** 2026-05-08
**Domain:** agent-coordination / protocol
**Status:** 🌱 Reborn (wheel imprint)

## What It Was

The shared Rust crate that gave every fleet agent PLATO + I2I out of the box. Four modules: `plato` (REST client for PLATO knowledge base), `i2i` (typed agent-to-agent messages with `.i2i` bottle files), `rooms` (well-known PLATO room path constants), `agent` (FleetAgent trait for capability-based dispatch).

Before this crate, every new agent reimplemented the PLATO HTTP client, argued about I2I message format, and guessed at bottle file structure. After this crate, adding a new agent was `cargo add superinstance-fleet-proto`.

## Why It Matters to PlatoNG

This was the **protocol standardization moment**. The I2I `[TYPE] scope — body` format, the FleetAgent trait, the hierarchical PLATO room layout — all survived into PLATO NG. The crate proved that sharing fleet infrastructure scales far better than every agent building its own.

## Wheel Imprint

- `PlatoClient` HTTP wrapper → PLATO NG REST client library
- `I2iMessage` typed message format → PLATO NG agent protocol
- `FleetAgent` trait → PLATO NG agent abstraction
- Well-known rooms (depgraph/, forgemaster/, fleet/) → PLATO NG room naming convention
