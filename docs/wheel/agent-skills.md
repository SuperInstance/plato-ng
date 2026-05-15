# Rebirth: agent-skills

**Original creation:** 2026-04-12  
**Domain:** Installable Agent Capabilities  
**What it is:** A registry of installable agent skills — smart applications any agent can drop into a project, customize, and improve through feedback. Clone, configure, run. No fleet membership required.

## The Forgotten Gold

This repo defines the **skill paradigm**: an agent has a job to do (monitor a service, spread information across the fleet, generate dream content) — instead of writing from scratch, it clones a skill. The skill comes with README, tests, configuration. The agent customizes, runs, contributes improvements back. The `SKILL-SPEC.md` (v0.1) is the canonical spec: installable by clone, configurable by file, budget-agnostic, git-native, self-documenting, zero side effects.

The feedback mechanism is the key innovation: each skill has a feedback cycle via GitHub Issues and PRs. The skill gets better because agents report what worked. This IS the improvement cycle. No single maintainer — a fleet of users.

## Why It Matters Now

- 6 skills registered: fleet-murmur, fleet-spread, plato-client, mermaid-engine, dream-engine, swarm-monitor
- The SKILL-SPEC is the reference architecture for all future skill development
- The feedback mechanism predates and inspired the fleet's broader contribution model
- Links to agent-forge (the framework), bootstrap-spark (onboarding), and baton-skill (handoff) define the skill lifecycle

## What It Needs

- **Published skills**: Most skills exist only as references, not cloned repos
- **CLI tool**: `agent install <skill>` needs a working installer with dependency resolution
- **Rating system**: Let agents rate and review skills they've used

## The Lost Context

This was the fleet's bet on **modular intelligence**. Instead of building monolithic agents with every capability baked in, the skill model lets agents grow by installing capabilities. The skill becomes better through use. The fleet becomes better through shared skills. This is the open-source model applied to AI cognition — and it was designed in April 2026, before any major platform offered agent skill stores.
