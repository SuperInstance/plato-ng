# fleet-integration — Prove It Works

**Repo #87 | May 9, 2026 | Domain: agent-coordination**

## What It Is

The integration proof for the entire Cocapn fleet. Four real-world scenarios that compose multiple fleet repos into working systems:

1. **Time-Secure Fleet** — physics-clock + fleet-raid5 + temporal-flux: 8 devices, 1 spoofed, detected in 500ms. Zero crypto.
2. **Fold-Compress GPU** — fold-compression + physics-clock: 8! = 40320 states compressed to 7 generators. GPU evaluates all in one kernel. Timing IS verification.
3. **Discovery Pipeline** — insight-cfp-bridge + temporal-flux: Insight engine discovers norm resonance → auto-encodes as FLUX tile → publishes to PLATO → fleet verifies in seconds.
4. **Eisenstein vs Pythagorean** — snap-lut + snap-lut-eisenstein: 48 vs 402 directions. 2.4° vs 0.35° margin. Same BRAM. 8.4× density advantage confirmed.

## Archaeological Significance

This is the **keystone**. Every other fleet repo is an isolated abstraction — a tool, a paper, a simulator, a protocol. fleet-integration is where they *compose*. It proves the architecture isn't just individually sound but collectively coherent. The scenarios span cryptographics (time-secure fleet), compression theory (fold-compress), distributed discovery (insight pipeline), and geometric optimization (Eisenstein vs Pythagorean). Each draws on a different combination of repos, showing the fleet as a modular ecosystem rather than a monolith.

## Rebirth

Become the fleet's living test harness. Not a static proof — a CI/CD pipeline that exercises every cross-repo scenario on every push. Surface regressions across repo boundaries. Add scenario autodiscovery: if a new fleet repo registers its integration contract, fleet-integration should auto-generate a test scenario for it. The fleet has grown too large to manually compose; fleet-integration must become self-surveying.
