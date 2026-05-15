# ai-character-sdk — The Agent Personality Blueprint

**Created:** 2026-01-10 | **Repo #4**

## What It Was

A unified Python SDK combining escalation engine, hierarchical memory, and outcome learning into a simple API for creating AI characters with consistent personalities, session-spanning memory, and adaptive behavior. "Characters with memory, personality, and decisions."

## Forgotten Gold

### The Three Pillar Architecture

The SDK's three core pillars became the foundation for today's PLATO agent design:

1. **Escalation Engine** (`decision/engine.py`) — When the character doesn't know something, it doesn't hallucinate. It escalates to a defined handler: a human, a more capable model, or a retrieval layer. This is the origin of PLATO's "graceful degradation" — agents know their limits.

2. **Hierarchical Memory** (`memory/hierarchical.py`) — Short-term (within conversation), medium-term (across sessions), long-term (permanent knowledge). Characters remember what matters and forget what doesn't. The L1-L4 memory hierarchy in PLATO comes directly from this.

3. **Outcome Learning** (`learning/outcomes.py`) — Characters track which responses led to successful outcomes and adjust behavior over time. "The more conversations, the better they get." This is the prototype of PLATO's continuous learning loop — agents that improve with use, not just training.

### Personality as Configuration

The `personality/traits.py` module treated personality as configurable parameters — "practical, direct, safety-conscious" was a config string, not hardcoded behavior. This pattern of "personality as data" later became PLATO's trait-based agent configuration system.

### The Fleet Integration Layer

The examples show how characters fit into the larger ecosystem:
- **ai-character-sdk** — character infrastructure (this repo)
- **actualization-harbor** — training harbor where characters level up
- **babel-vessel** — multilingual character deployment
- **cocapn** — fleet coordination for character agents

This was the first articulation of the multi-repo fleet architecture that PLATO now lives in.

### Finn the Paladin

`examples/finn_the_paladin.py` contains a full character implementation demonstrating memory, personality persistence, and escalation in a narrative context. It's the prototype of PLATO's personality-driven agents — characters that feel like characters, not tools.

## Why It Matters

ai-character-sdk is the first proof that agents could have persistent personality, memory, and learning in a practical SDK. Every PLATO agent today inherits from this design — escalation when uncertain, memory across sessions, learning from outcomes, personality as configuration. It's the soul of the fleet.

**Status: Active | Lang: Python | 42KB**
