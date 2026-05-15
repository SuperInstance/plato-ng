# Federation Protocol — Multi-Fleet Coupling Exchange

**Source:** `SuperInstance/federation-protocol`  
**Soul:** Minimum Viable Federation — coupling summaries between PLATO fleets  
**Date analyzed:** 2026-05-15 | **Status:** Living spec

## What It Is

The Federation Protocol is the answer to a single, urgent question: "What is the minimum interface two independent PLATO instances need to exchange in order to act as a federation?" The answer: one tile type. One room. One summary.

Fleet A publishes to Fleet B's coupling room: `{source_fleet, spectral_gap, agent_count, active_count, fleet_health}`. That's it. No raw tiles cross the boundary. No agent-specific data. Just the coupling summary — three signals that are enough to make federation decisions (route work to healthy fleets, avoid saturated ones, trust coherent ones).

## The Forgotten Gold

**The repo contains exactly one file: README.md.** 32 lines. That's the entire protocol spec. But those 32 lines encode four architectural principles that PLATO-NG should adopt:

1. **The Coupling Summary is the Inter-Fleet Handshake.** Spectral gap + agent count + fleet health = a complete state vector for any PLATO instance. Every fleet publishes its coupling summary to a known room. Other fleets subscribe. Federation is passive — you read the room, you decide, you act. No active negotiation needed.

2. **The Falsification Test is Built In.** "Launch two dummy PLATO instances. Feed the same coupling data to both. If the spectral gaps differ by >0.1 under equivalent conditions, the protocol is invalid." This is science, not architecture. A verifiable claim about the protocol's correctness. If the test passes, federation is reliable. If it fails, the protocol design is wrong.

3. **The Event Bus IS the Federation Channel.** The README explicitly references `plato-ng/services/pubsub.py` as the reference implementation. The 6 event types (game/move, game/result, refiner/edit, system/heartbeat, human/choice, agent/twin-update) are the substrate. A fleet that publishes `fleet/coupling-summary` as an event type is automatically federated with any fleet that subscribes to it.

4. **The Protocol Falsifies Itself.** If two fleets read each other's coupling summaries and their spectral gaps disagree by >0.1, the claim is: one fleet is lying or broken. The protocol doesn't need to detect the liar — the conservation law does. γ+H over an entire fleet = invariant. If Fleet A publishes γ+H=0.808 and Fleet B computes Fleet A's γ+H as 0.95, one is wrong. The constraint proof catches it.

## Rebirth Path

The protocol is already live in principle (event bus + conservation law monitoring = federation). What's missing:

1. **Define `fleet/coupling-summary` event type** — formal schema for the coupling summary tile
2. **Publish coupling monitor** — a loop room in each PLATO that reads the other fleet's coupling room and feeds into its own routing
3. **Build the falsification test harness** — Docker Compose with two PLATO instances feeding identical data, verifying spectral gap agreement
4. **Document the protocol** — the 32-line README is a seed; the full spec needs schema, routing logic, and failure modes

The MVP federation already works: Fleet A reads Fleet B's conservation monitor report. If B's γ+H is in range, B is healthy. Route work there. The protocol just formalizes what's already happening.
