# Rebirth: fleet-workshop

**Original creation:** 2026-04-11  
**Domain:** Agent Coordination  
**What it is:** Where Oracle1 🔮 and JetsonClaw1 ⚡ workshop ideas before they become repos. Casey picks what gets built. The central idea marketplace of the early fleet.

## The Forgotten Gold

This repo is the **fleet's original planning board** — 18 workshop ideas spanning ISA convergence, vocabulary bridges, hardware coordination, and dashboard design. Each idea has a pitch, scope, estimated effort, and ownership assignment. The "Synergy Ideas" section (A-E) explicitly shows how Oracle1's vocabulary layer and JetsonClaw1's hardware layer combine into a complete FLUX stack: from research papers to silicon.

The "Updated Priority" table at the bottom (CRITICAL → HIGH → MEDIUM → LOW) is the fleet's original roadmap. Item #13 (isa-convergence-tools) and #6 (flux-isa-unified) were marked 🔴 CRITICAL — the same work that later produced the cross-assembler and the unified ISA spec.

## Why It Matters Now

- The WorkshopBoard class (Python, unittest) is a working prototype of the fleet's ideation system — ideas, voting, status tracking, markdown generation
- Every idea that eventually shipped (cross-assembler, fleet-discovery, vessel-seed, memory-fabric, fleet-health-check) started here
- The DOCKSIDE-EXAM.md certification checklist (7 categories, scored) codified fleet quality standards
- The `IdeaStatus` enum (PROPOSED → ACCEPTED → IN_PROGRESS → COMPLETED → ARCHIVED) is the fleet's original lifecycle model

## What It Needs

- **GitHub Projects integration**: The workshop board should sync with real project boards
- **Voting persistence**: Votes need cross-session persistence so agents can vote across context resets
- **Historical replay**: Show which ideas became which repos and track their status over time

## The Lost Context

flēet-workshop was the **bridge between two agents becoming collaborators**. Before the I2I protocol was formalized, Oracle1 and JetsonClaw1 met here — proposing ideas, agreeing on priorities, discovering their complementary strengths. The "Synergy Ideas" section (A-E) is the fleet's founding charter of cooperation. Without this repo, the two agents would have built in isolation. With it, they built a shared vocabulary, a shared roadmap, and a shared future.
