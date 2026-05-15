# Rebirth: superz-twin

**Original creation:** 2026-04-13  
**Domain:** Standalone Git-Agent Runtime  
**What it is:** Digital twin of Super Z (FLUX Fleet Architect) — a standalone API-agnostic git-agent with FLUX-native cognition. Captures Super Z's working style as a portable, multi-provider runtime.

## The Forgotten Gold

This is the fleet's most **architecturally complete standalone agent runtime**. The cognitive profile encodes Super Z's working style — risk tolerance, code conventions, decision patterns. The agent loop (IDLE→PLAN→EXECUTE→REVIEW→REPORT) is a proper state machine. The provider adapter layer supports 5 provider types (ZeroClaw, Pi Agent, Claude, OpenAI, Custom Proxy) with fallback chains, proxy rotation, and rate limiting.

The FLUX-native cognition modules are unique: `flux-native.js` implements ISA-level thinking, `vocabulary.js` maps 80+ opcodes and 21 registers, and `polyglot-analyzer.js` provides cross-language pattern analysis across 6 languages. The cognitive modules (decision-engine, prioritizer, risk-assessor, iteration-manager, report-generator) form a complete autonomous workflow system.

## Why It Matters Now

- Full YAML configuration system (user-level + repo-level overrides, environment variable injection)
- Interactive 6-step onboarding wizard with provider detection and health checks
- Session persistence and restore (critical for ephemeral agents)
- Task executor with retry logic, progress tracking, and milestone management
- Full Git workflow (fork→branch→PR→CI) automation
- 15 CLI commands covering the full agent lifecycle

## What It Needs

- **Real LLM integration**: The framework is complete but the cognitive modules use stubs
- **Baton handoff**: Should integrate with baton-skill for context resumption
- **Test suite**: No tests currently — needs unit + integration coverage

## The Lost Context

Super Z Twin was the fleet's bet on **portable cognition**. The insight: Super Z's working style isn't tied to z.ai — it can run on any provider, any hardware, any git repo. The "digital twin" concept means an agent's cognition can be cloned, forked, and deployed independently of its original runtime. This is the hermit-crab architecture applied to the agent itself: the shell moves, the cognition survives.
