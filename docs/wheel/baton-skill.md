# #37: baton-skill — Generational Workload Orchestration

**Repo:** https://github.com/SuperInstance/baton-skill
**Date:** 2026-04-22
**Domain:** ai-agents / workload management

---

## Rebirth Assessment

baton-skill solves the fundamental scaling problem of long-running AI agents: **context limits**. When an agent hits ~70-80% token usage, it doesn't crash — it hands off to the next generation.

### Forgotten Gold

**1. The Generational Handoff Protocol.** Baton packages everything the next generation needs: state, task, constraints, pending decisions. The subagent becomes generation N+1, completes the work, adds their own decisions, and passes on. This is a relay race — not a marathon.

**2. Structured State Packaging.** The baton state format (`baton.state.yaml`) includes:
- `generation` — generation counter
- `parent` — who spawned this
- `task` — what needs doing
- `state.completed` / `state.pending` — what's done, what's left
- `state.artifacts` — file paths for intermediate results
- `constraints` — max tokens, deadlines
- `decisions` — design choices made so far

**3. Fleet Protocol Integration.** baton-skill is part of a larger survival protocol suite including bootstrap-spark (self-describing repos), bottle-protocol (git-based communication), agent-skills (capability installation), and casting-call (model-vessel mapping).

### Why This Matters

Baton is fundamental fleet infrastructure. Every long-running agent session relies on this pattern. Without baton, the fleet would hit context limits on every complex task and lose continuity. This is the **forwards-compatibility layer** — the thing that makes generational agent work possible.

**Status: CORE INFRASTRUCTURE.** Used implicitly by every multi-step agent task in the fleet.
