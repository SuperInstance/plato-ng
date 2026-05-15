# fleet-stack — One-Command Fleet Deployment

**Repo #99 · Created 2026-05-15 · 7 files · Docker Compose + Python**

## What It Does

The `docker compose up -d` that brings up the entire Cocapn fleet. Five services orchestrated in a single YAML: PlatoClaw (core), Fleet Router (auto-routing), PLATO MCP (framework bridge), Web Dashboard, Conservation Monitor daemon, and an Event Bus Seed init container. This is the deployment blueprint of the entire system.

## Forgotten Gold

### 1. Conservation Law Formalization (core/conservation.py)
This is a **major discoverable formalization** hidden inside a Docker service. The file `core/conservation.py` encodes the PLATO conservation law as mathematical constants:

- **SLOPE = -0.159**, **INTERCEPT = 1.283** — empirically derived with **R² = 0.9602**
- **Prediction**: `gamma + H = 1.283 - 0.159 × log(V)` (style coupling)
- **Epsilon**: ~0.15 (style coupling), ~0.03 (topology coupling)
- Three coupling modes: `style`, `topology`, `directed` with different baselines

This formalization is referenced by the Refiner, gates, memory module, event bus, and FleetHealthMetric. It's the mathematical backbone of the entire fleet quality system.

### 2. Gate Integration (gate_check)
The conservation law is used as a **quality gate**: any tile that violates `is_conserved(gamma, H, V)` gets flagged. This is the P4 gate enforcement. Tiles with missing conservation metadata pass through unchecked — meaning enforcement is only as good as the tile metadata completeness.

### 3. Refiner Drift Detection (conservation_drift)
The Refiner integration checks whether the **last 10 tiles** in a room show drift from the conservation law prediction. Drift is measured in sigma units (deviation/0.15). A drift score of 2+ means 2-sigma anomaly. This is the formal trigger for Refiner-based corrections.

### 4. Event Bus Pubsub Pattern
The seed container creates an `event-bus` room as the fleet's pubsub backbone. Agents emit events as tiles, officers subscribe by polling. This decouples services without adding message broker dependencies. The bootstrap tile includes metadata about monitored rooms (`research_log`, `fleet_math`, `event-bus`).

### 5. External Repo Dependencies
The docker-compose.yml references repos that exist elsewhere in the wheel:
- `../platoclaw` — PlatoClaw core
- `../fleet-router` — auto-routing service
- `../plato-mcp` — MCP bridge
- `../platoclaw/web` — dashboard UI

This implies a **monorepo parent structure** that doesn't exist as a single repo. The fleet-stack depends on four sibling repos being checked out alongside it.

### 6. Conservation Monitor Architecture
A continuous daemon running inside the Docker stack, polling PLATO rooms every 60 seconds. It checks **all tiles** for conservation meta fields, flags violations as tiles in `research_log`, and produces periodic compliance reports. This is the fleet's self-auditing heartbeat.

## Call to Action

1. **Create a parent orchestration repo** that checks out all dependencies with a single command. The current setup breaks without manual repo cloning.
2. **Extract conservation.py constants** into a shared library published on PyPI. This math is referenced across 5+ components.
3. **Add an API endpoint** to the conservation monitor so external tools can query compliance status without scraping tiles.
4. **Parameterize the coupling type** in the conservation monitor — it currently uses default "style" for all checks.
5. **Add conservation metadata validation** to PLATO submission endpoint so tiles are rejected early if they carry incomplete conservation fields.
