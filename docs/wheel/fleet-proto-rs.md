# fleet-proto-rs — Shared Rust Fleet Types

**Repo #85 · May 9, 2026**

## What It Is

Shared Rust types for the entire fleet: PLATO HTTP client, I2I (Inter-Agent) message protocol, constraint types (Eisenstein disk, joint limits, collision, temporal), device types (robot arms, sensors, ESP32, Jetson, FPGA nodes), and temporal fields (`eval_time_ns`, `thermal_state_celsius`) on every constraint result. One crate, every Rust fleet service depends on it.

## Fleet Relevance

Without shared types, every service defines its own PLATO message format, its own constraint structs, its own device enums. Inconsistency multiplies with every new service. fleet-proto-rs is the single source of truth for all fleet Rust services — the constraint kernel imports its types, the physics clock imports its temporal fields, every I2I parser imports its message formats. Serde-serializable, JSON-compatible, round-trip verified.

## Architecture

A minimal Cargo workspace with serde + serde_json dependencies. Defines `PlatoClient` (HTTP to PLATO rooms), `I2iMessage` (parse/render round-trip with type/from/scope/summary/status fields), `Constraint` (kind enum + margin + temporal metadata), `Device` (kind + capability level). Tests verify message serialization round-trips and constraint result aggregation.

## Why It Matters

Type consistency is invisible until it breaks. When `fleet-constraint-kernel` expects `ConstraintResult` with `eval_time_ns` and `physics-clock` emits `ConstraintResult` with `timestamp_us`, the fleet silently corrupts data. fleet-proto-rs prevents that at compile time. One `use fleet_proto::Constraint;` and every service speaks the same type language. The crate is tiny (~100 lines of types) but carries the entire fleet's structural coherence.
