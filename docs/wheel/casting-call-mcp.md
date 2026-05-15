# Casting-Call MCP — Model Selection Consultative Database

**Repo #84 · May 9, 2026**

## What It Is

A consultative MCP (Model Context Protocol) server that agents use to choose the right model for the right task. Every voyage needs different hands — this server tells you who to board, at what temperature, and with what prompt prefix. Backed by real evaluation data that grows with every task. Integrates as a tool via any MCP client (Claude Code, OpenClaw, custom agents).

## Fleet Relevance

The fleet runs many models across many nodes. Casting-Call MCP is the routing layer: a task comes in, the server queries its evaluation database, and returns the optimal model recommendation with temperature and prompt prefix. Historical data (`cast-log.json`) feeds back into the recommendation engine. A trust module scores model reliability. A federation module bridges across MCP servers for multi-cluster routing.

## Architecture

Node.js MCP server using `@modelcontextprotocol/sdk` (stdio transport). `index.mjs` exposes tools: `query` (recommend model for task), `stats` (model performance overview), `add` (log new evaluation), `inspect` (model details). `federation.mjs` handles cross-server model routing. `trust.mjs` maintains per-model trust scores based on evaluation history. `data/` stores the model registry, evaluation logs, and signature profiles.

## Why It Matters

Model selection is a fleet-wide problem. Different tasks need different models, temperatures, and prompt strategies. Casting-Call MCP eliminates guesswork — every recommendation is backed by logged evaluations, trust-weighted, and federated across clusters. It's the mate that knows which crew member is best for which watch, and keeps the logbook to prove it.
