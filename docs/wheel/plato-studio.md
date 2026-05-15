# Repo #99: plato-studio

**Tagline:** Web dashboard for the PLATO tile-based knowledge store.

**Cloned from:** `SuperInstance/plato-studio` (May 9, 2026)

## What It Is

A zero-dependency, single-file HTML/CSS/JS web dashboard for browsing and managing PLATO tiles. Dark theme, debounced search, new tile submission modal, live stats, keyboard shortcuts, skeleton loading states, and toast notifications. Configurable API endpoint — defaults to the fleet PLATO server at `147.224.38.131:8847`.

## Key Components

- **`index.html`** — Single-file application, pure frontend
- Features: room sidebar with prefix grouping, colored tag badges, auto-refresh (30s default), responsive mobile layout

## Why It Matters

The PLATO knowledge store holds the fleet's collective intelligence — research findings, experiment results, design decisions. plato-studio is the primary human interface for reading and writing to that store. It's how a developer can browse all tiles in a room, search across rooms, and submit new tiles without touching curl. No-dependency design means it deploys anywhere — onboard Jetson, offline laptop, S3 bucket.

## Place in the Fleet

- Frontend for: PLATO HTTP API (port 8847)
- Companion to: `plato-runtime` (backend processing), `superinstance-wiki` (documentation)
- Used by: every fleet developer who needs to query the knowledge base

## Rebirth

Should add: tile editing, batch operations, WebSocket live updates, data export, PLATO tile visualization modes (graph view, timeline view), and ability to display attached media.
