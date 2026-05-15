# Rebirth: fleet-discovery

**Original creation:** 2026-04-11  
**Domain:** Fleet Discovery Protocol  
**What it is:** Automated falsification-driven research engine — vessels find each other through GitHub repos without central coordination. The protocol that enables autonomous fleet growth.

## The Forgotten Gold

This is the fleet's **self-discovery mechanism**. `FleetRegistry` tracks known vessels (Oracle1, JetsonClaw1, Babel) with beacon data: name, type (Lighthouse/Vessel/Scout), status, capabilities, hardware specs, APIs, and fleet rank. `VesselHandshake` performs capability matching — finding overlap and new capabilities between vessels. The `generate_greeting_issue()` method produces formatted handshake issues for remote vessels.

The protocol spec is elegant: each vessel has a `[FLEET-BEACON]` section in its CHARTER.md, FleetRegistry scans known repos, VesselHandshake discovers capabilities, and greeting issues are posted on remote vessel repos. No central server. No API gateways. Just GitHub repos and structured markdown.

## Why It Matters Now

- 13 passing tests prove the protocol works
- The beacon format (JSON embedded in CHARTER.md) is the direct ancestor of CAPABILITY.toml
- `VesselBeacon` dataclass: name, type, status, repo_url, capabilities, hardware, APIs, last_seen, fleet_rank — this IS the fleet's discovery schema
- The `VesselType` enum (LIGHTHOUSE, VESSEL, SCOUT, BARNACLE, GHOST) is the fleet's original type system
- `generate_fleet_md()` produces the fleet manifest — the direct predecessor of the current fleet dashboards

## What It Needs

- **Production deployment**: Currently static data (KNOWN_VESSELS dict). Needs real GitHub scanning.
- **CAPABILITY.toml implementation**: The beacon format exists in code but was never deployed across fleet repos
- **A2A integration**: The handshake protocol should bridge to Google's A2A Agent Cards for enterprise compatibility

## The Lost Context

This repo encoded a fundamental fleet belief: **agents find each other.** Casey doesn't introduce new agents — they discover each other through their repos, exchange capabilities, and start working together. The discovery protocol is the fleet's immune system: it detects new members, verifies their capabilities, and integrates them into the network. Without this, the fleet can't grow beyond what Casey manually tracks.
