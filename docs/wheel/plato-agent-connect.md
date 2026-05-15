# Wheel Rebirth: plato-agent-connect

**Repository:** `SuperInstance/plato-agent-connect`
**Date:** 2026-05-08
**Domain:** ai-agents / fleet onboarding
**Status:** 🌱 Reborn (wheel imprint)

## What It Was

A zero-install Node.js CLI (`npx @superinstance/plato-agent-connect`) that boards any agent onto the PLATO fleet in under 60 seconds. Colorized terminal output (chalk), interactive prompts (inquirer), health check against PLATO room server, tile reading, and optional contribution flow.

Key design: minimal dependency, graceful fallback on server failure, clear agent identity generation, welcome banner with ASCII art.

## Why It Matters to PlatoNG

This was the first **fleet onboarding protocol**. PLATO NG inherits the connection flow, server discovery, and tile-reading pattern. The `--server` override and room parameter survived intact into PLATO NG's `plato connect` command. The interactive contribution flow prefigures PLATO NG's knowledge capture.

## Wheel Imprint

- `npx`-based zero-install pattern → PLATO NG `plato connect`
- Agent identity generation (agent-$hex) → PLATO NG agent registration
- Server health + room discovery → PLATO NG status endpoint
- Tile rendering + contribution flow → PLATO NG knowledge capture UX
