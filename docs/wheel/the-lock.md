# The Lock — 8 Reasoning Strategies, Zero Dependencies

**Created:** 2026-05-11 | **Repo #120 — Structured Self-Debate Engine**

## What It Was

A single-file Python reasoning server. Submit a question. The Lock runs 5 rounds of structured self-debate: initial answer, self-critique, counter-argument, synthesis, final stress test. Eight reasoning strategies available (socratic, adversarial, decomposition, steel-man, red-team, metaphor, teaching, bootstrap). **Zero dependencies — pure Python stdlib.**

Named for the canal lock metaphor: the agent enters at one level and through progressive rounds of structured self-debate rises to another.

## Forgotten Gold

### The Lock Prefigures the Tripartite Room

The Lock's 5-round protocol (answer → critique → counter → synthesis → stress) is a single-agent version of the tripartite room (#103) where three agents occupy positions. **The Lock proves structured debate works with one agent.** The tripartite room extends it to three. The same schema.

### 8 Strategies = 8 Shells

The reasoning strategies map directly to PLATO armor shells: Socratic = questioner, Adversarial = critic, Decomposition = analyst, Steel-man = advocate, Red-team = auditor, Metaphor = mapper, Teaching = tutor, Bootstrap = founder. **This is the PLATO shell roster in prototype form.**

### HTTP API Pattern for Reasoning

`POST /start` → `POST /next` per round → `GET /strategies`. This is the canonical API pattern for an agent that reasons iteratively. Every fleet agent that does multi-round reasoning should use this interface. The Lock's HTTP API is the reference design.

## Why It Matters

The Lock proves that sophisticated multi-round reasoning doesn't need MCP, vector stores, or any infrastructure. Pure stdlib. One file. It's the counterargument to every "you need a 12-tool stack for reasoning" claim in the fleet.

For plato-ng: The Lock's API is the template for expert room reasoning. Each round maps to a PLATO tile. The 8 strategies map to 8 shell personas. Zero dependency deployment means it runs on ESP32-class hardware in the fleet-vessel-core (#73).

**Score: 75/100 | Lang: Python | 1 file | 0 deps | 8 strategies**
