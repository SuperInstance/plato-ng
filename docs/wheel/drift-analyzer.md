# Repo #96: drift-analyzer

**Tagline:** Precision drift analyzer — "The boat sinks at iteration 28."

**Cloned from:** `SuperInstance/drift-analyzer` (May 9, 2026)

## What It Is

A Rust library and CLI that measures floating-point precision drift under cumulative operations. Born from the **Narrows scenario** — a unit vector under repeated 1° rotations. FP32 destroys the signal at iteration ~200. BF16 at ~50. Only FP64 and integers survive.

## Key Components

- **`src/lib.rs`** — Core `DriftAnalyzer` struct, `DriftReport`, `Precision` enum. Methods for rotation drift, Eisenstein multiply drift, narrows comparison
- **`src/main.rs`** — CLI: `--narrows`, `--precision f32`, `--compare-all`, `--eisenstein`
- Zero external dependencies (pure `std`), Edition 2021

## Why It Matters

Constraint theory requires exact arithmetic. When proving geometric algebra identities — Eisenstein integers, rotation matrices, wedge products — floating-point drift kills proofs. drift-analyzer is the diagnostic tool that tells you which precision formats are safe and which sink first. The Narrows report (the boat metaphor) is both documentation and truth.

## Place in the Fleet

- Companion to: `constraint-bench-suite` (which benchmarks throughput — drift-analyzer checks correctness)
- Part of the precision verification pipeline for any constraint-theory repo
- Results inform which precision to use where

## Rebirth

Should evolve into a CI-native precision gate: "does this new kernel pass the Narrows at tolerance 1e-9 for 100K iterations?" Multi-architecture (ARM vs x86 drift profiles), GPU FP64 vs CPU FP64 comparison, and automatic precision recommendation engine.
