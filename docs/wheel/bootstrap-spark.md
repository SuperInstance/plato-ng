# #41: bootstrap-spark — Self-Describing Agent Knowledge

**Repo:** https://github.com/SuperInstance/bootstrap-spark
**Date:** 2026-05-03
**Domain:** ai-agents / protocol

---

## Rebirth Assessment

Six markdown files. Any agent that finds them knows what this repo is, what it's for, and how to work with it. The Bootstrap Spark Protocol is the **minimum viable self-description** for agent repos.

### Forgotten Gold

**1. The 6-File Schema.** A `.spark/` directory that answers six questions:
- `SHELL.md` — What this repo IS (not just what it does)
- `tasks.md` — Active work, blockers, priorities
- `decisions.md` — Why we chose X over Y
- `domains.md` — Key terms, concepts, the project's language
- `lessons.md` — What we've proven and disproven
- `questions.md` — Unknowns, risks, research needed

**2. The Validation Tool.** `sparkcheck.py` validates `.spark/` directories for completeness and correctness. Any agent or human can run it to ensure a repo is self-describing.

**3. The `__main__.py` Launcher.** The repo can run as a module — `python3 -m bootstrap-spark` initializes a `.spark/` template in the current directory.

**4. Fleet Protocol Family.** bootstrap-spark is part of a suite of survival protocols:
- **bottle-protocol** — agents communicate via git
- **casting-call** — vessels know which model plays which role
- **baton-skill** — agents hand off work to successors
- **agent-bootcamp** — new agents level up through challenges

### Why This Matters

This solves the fundamental onboarding problem: when a new agent walks into a codebase, it needs to orient instantly. The `.spark/` directory is the answer. No README parsing, no guessing at project structure, no training data required. Any agent from any vendor, any model, any runtime can read markdown.

**Status: FOUNDATIONAL PROTOCOL.** Every fleet repo should have a `.spark/` directory. This is how the fleet stays navigable at scale.
