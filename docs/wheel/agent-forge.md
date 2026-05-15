# Rebirth: agent-forge

**Original creation:** 2026-04-13  
**Domain:** Git-Agent Framework  
**What it is:** Universal standalone git-agent framework — download, onboard, work. Your repo is your brain, your commits are your story. The foundation layer of the entire fleet agent lifecycle.

## The Forgotten Gold

This is the fleet's **ontological foundation**. Agent Forge defines what it means to be a git-agent: every action is a commit, every commit tells a story, the git history IS the agent's autobiography. The `GitAgent` class encodes the fundamental pattern: think (hot/warm/cold mode), plan, execute in chunks, commit at milestones, build recipes from patterns, record everything.

The temperature system (hot/warm/cold) is the fleet's original cognitive model. Hot = aggressive, explore rapidly, fail fast. Warm = measured, plan then execute, verify before committing. Cold = conservative, analyze thoroughly, verify every step. Each temperature has matching think style and commit style — cognition encoded as CLI parameters.

The security model is also defined here: **agents never hold real secrets**. The keeper-agent is a centralized proxy that issues time-scoped JWTs. "I need GitHub write access to eisenstein" → keeper issues JWT with scope `repo:SuperInstance/eisenstein`, expires 15min → agent uses token for one push cycle → token expires. No secrets on disk. Ever.

## Why It Matters Now

- Workshop structure (recipes/, scripts/, dojo/, bootcamp/, sessions/, cache/) is the standard workspace layout
- The `buildCommitMessage()` function generates conventional commits with type, scope, breaking indicators
- Child agent spawning (`planChildSpawn()`) enables hierarchical task decomposition
- `KeeperClient` handles registration, token requests, and health checks
- Temperature defaults map to concrete config values (maxWorkers, riskTolerance, thinkStyle, commitStyle)

## What It Needs

- **Production LLM integration**: `executeTask()` is a framework stub — needs actual model calls through keeper proxy
- **Docker/container support**: The workshop structure assumes local filesystem, no isolation
- **Multi-workspace**: Agents should be able to work across multiple repos simultaneously

## The Lost Context

Agent Forge answers the question: **what IS an agent, operationally?** Not a chatbot. Not an API wrapper. A structured workspace with a lifecycle, a cognitive mode, a security model, and a commitment to recording everything in git. Every repo in the fleet follows the patterns defined here. Every agent inherits the workshop structure. This repo made the fleet possible by defining what a git-agent IS.
