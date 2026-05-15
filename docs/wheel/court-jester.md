# Court Jester — The Cheapest Voice in the Room

**Created:** 2026-05-11 | **Repo #117 — Divergent Thinking at $0.02/dialogue**

## What It Was

A TypeScript agent running ByteDance/Seed-2.0-mini via DeepInfra at roughly **$0.01–$0.05 per dialogue**. The designated fool. The idea pinball. The one who says what expensive models won't. Iterative dialogue pattern — not one-shot generation — where the jester refines random ideas through conversation loops.

Architecture: expensive agents (GLM-5.1 at $0.50, DeepSeek at $0.30) use the jester as a springboard — cheap divergent thinking seeds expensive convergent reasoning.

## Forgotten Gold

### The Reason Seed-2.0-Mini Matters for Fleet Economics

The jester proves the economics of agent fleets: **you don't deploy $0.50 models for idea generation.** You deploy a $0.02 model that's explicitly divergent, then feed the best ideas to an expensive model for refinement. The fleet-router (#188) should route by role, not just capability — jester role always goes to the cheapest available.

### "Fool" Is a Strategy, Not a Limitation

The README frames the jester as a positive design choice: "A ship that only carries gold-class passengers sinks in a calm sea." The jester shouts "THAT LOOKS LIKE A WHALE" even when it's a log. This is the design philosophy for the entire cheap-model tier in the fleet. **Not a degraded expensive model — a purpose-designed divergent thinker.**

### Dialogue-First Ideation Pattern

The core pattern is iterative dialogue — not one-shot generation. Multiple back-and-forth exchanges refine random ideas. This maps to The Lock's (#120) multi-round protocol: the jester is The Lock in divergent mode with a cheap model. The same architecture, different shell.

## Why It Matters

This repo contains the fleet's economic model for model selection. Every agent fleet needs:
- 1 expensive convergent thinker (GLM-5.1, $0.50)
- 2-3 medium reasoning models (DeepSeek, $0.30)
- N cheap divergent thinkers (Seed-2.0-mini, $0.02)

The jester is the template for the cheap tier. Without it, the fleet defaults to deploying $0.50 models for brainstorms — the same anti-pattern the entire fleet-router economy exists to fix.

For fleet-router (#188): jester pattern = cheapest route for "generate" and "divergent" intents. For casting-call (#83): the jester is the prototype for the "generator" role.

**Score: 70/100 | Lang: TypeScript | DeepInfra Seed-2.0-mini | $0.02/dialogue**
