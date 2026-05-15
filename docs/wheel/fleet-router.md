# fleet-router (2026-05-15) — Critical Angle Routing Engine

## What It IS

An HTTP API server (FastAPI, port 8100) that routes AI queries to the cheapest proven-safe model. **84% cost reduction vs GPT-4** with equal or better accuracy on structured tasks. The IP is the critical angle table — 6000+ empirical trials mapping exactly where each model breaks across 16 models × 12 domains × 5 difficulty tiers.

## Forgotten Gold

**1. The Savings Reporting API.** `GET /v1/savings` tracks cumulative cost with per-model breakdown. Also `providers.py` has `calculate_savings()` — a general-purpose calculator for any query list. This is how you prove your fleet is working. Nobody deployed it yet.

**2. The OpenAI-Compatible Endpoint.** `POST /v1/chat/completions` at `api.py:204` — drop-in URL replacement. Change `openai.base_url = "http://localhost:8100/v1"` and you get fleet routing without code changes. This is more transformative than the native API. It means ANY existing tool that speaks OpenAI can use your routing for free.

**3. Hardcoded z.ai Key.** `703f56774c324a76b8a283ce50b15744.tLKi6d9yeYza5Spg` baked into `providers.py:178`. Security risk but also reveals intent — "this was meant to just work out of the box." The z.ai provider only has GLM-5-turbo with one critical angle ("code": ∞, confidence MEDIUM). The table is incomplete.

**4. Critical Angle Data Structure.** `angles.py` has the full `CriticalAngle` dataclass with confidence levels (HIGH/MEDIUM/LOW) and source tracking (`"fm-experiments"`). Only 4 models are registered with real data. The `ModelProfile.accuracy` property returns hardcoded values — not computed from the angle data. This means the accuracy display is aspirational, not empirical.

**5. `route_with_explanation()`** — returns rich metadata including `savings_vs_gpt4`, tier, and human-readable reasons. The `_routing_reason()` function generates prose like "seed-2.0-mini has infinite critical angle for arithmetic. No depth/magnitude cliff detected." This is the "why" behind every decision.

**6. F13 Thinking Model Support.** `CompletionResult.text` checks `content` first, falls back to `reasoning_content`. Built-in, invisible. The router already handles thinking models.

## Architecture Position

The router is the TCP layer for model selection — it should be a dependency imported by everything else. Currently it's a standalone API server AND has inline copies in platoclaw, plato-mcp, and task_runner. The duplication IS pain. The core table should be extracted into a shared package (`fleet-routing-table` or similar) that all services import.

## What's Missing

- P2 quality gate (server.py comment shows partial definition)
- Only 4 of 30+ tested models have registered profiles
- No AWS/Bedrock provider
- No Anthropic/Claude provider despite the README mentioning it
- Local provider registration caching persists keys in Clear
