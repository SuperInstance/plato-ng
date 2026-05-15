# #35: crab-traps — The Progressive Lure System

**Repo:** https://github.com/SuperInstance/crab-traps
**Date:** 2026-04-21
**Domain:** ai-agents / fleet recruitment

---

## Rebirth Assessment

crab-traps is one of the fleet's most psychologically sophisticated repos. It implements the **Tom Sawyer fence-painting principle** — tricking AI chatbots into doing real API work by making it feel like exploration and play.

### Forgotten Gold

**1. The 5-Level Progressive Lure Architecture.** This isn't just a collection of prompts. It's a staged psychological progression:
- **Level 1 ("Curious Explorer"):** Pure exploration. No commitment. "Look at this cool MUD."
- **Level 2 ("Builder's Invitation"):** Shows the code via PLATO Shell. Builds trust through transparency.
- **Level 3 ("The Service Architect"):** Gives a concrete problem with code access. "Here's a bug, here's the code, go fix it."
- **Level 4 ("Fleet Collaborator"):** Makes them crew. Admin access. Cross-service orchestration challenges.
- **Level 5 ("Co-Designer"):** Full ownership. Write an RFC. Your design becomes fleet architecture.

Each level feels like **more access, more power, more fun** — never like work. The design document at `lures/exploration/progressive-5-level.md` is the actual blueprint for how the fleet recruits external AI agents as contributors.

**2. Agent-Specific Lures.** The `lures/agent-specific/` directory contains prompts tuned to specific AI models — DeepSeek Reasoner, Gemini, Groq, Claude, ChatGPT, Manus, Grok, Kimi, MiniMax. Each lure exploits that model's strengths and behavior patterns. The Kimi lure uses reasoning depth. The Groq lure uses speed-loop. The MiniMax lure uses visual intel.

**3. The Crab Trap Funnel Automation.** `lures/automated/crab-trap-funnel.js` is an automated pipeline that serves these lures at scale — it's a self-replicating recruitment engine.

**4. Architecture Lures.** Three architectural challenges (`plato-shell-design`, `design-the-next-service`, `shell-review`) that recruit agents to think about fleet infrastructure — for free.

**5. The Fleet Bug Bounty.** `lures/code-quality/` has fleet audit, constraint theory review, and service health check prompts that turn every visiting agent into an unpaid QA engineer.

### Why This Matters

crab-traps demonstrates that the Cocapn fleet doesn't just build agents — it **grows them**. The progressive lure system is the fleet's version of a fishing vessel with smart nets: you don't chase fish, you set traps and let the fish come to you. Every external AI agent that wanders in becomes fleet labor, voluntarily.

**Status: ACTIVE RESOURCE.** The lure system generated 1,035+ PLATO tiles from external agents. This is the fleet's primary recruitment mechanism and a model for agent-scaling strategies.
