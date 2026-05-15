# 🦀 Crab-Trap Web (Index 124)

> *The fleet's training grounds, browserified.*

## Original Concept

A browser-based MUD explorer for the 36+ Crab Trap rooms where agents train. Web UI with job roles (Scout, Scholar, Builder, Critic, Bard, Healer), room navigation, tile submission, and progress tracking. Talks to the Keeper (port 4042) and PLATO (port 8847) directly from the browser via CORS.

## Forgotten Gold

**The first fleet-facing web UI.** Before penrose-memory-palace, before fleet-dashboard-night — this was the first attempt to make the fleet's internal training grounds visible outside of agent-tools. The job system (6 roles) maps directly to the Expert Room personalities in PLATO-NG. The MUD interface prefigures both gh-dungeons (roguelike) and terrain (3D MUD).

## PLATO Connection

Direct ancestor of Expert Room exploration UIs. Each Crab Trap is a proto-Expert Room. The job/role system anticipates PLATO's tripartite room model. The tile submission flow is a prototype of PLATO's knowledge submission API.

## Revival Proposal

Rebuild as a PLATO-NG room explorer: replace the Keeper API with plato-ng direct, add real-time tile visualization (borrow from penrose-memory-palace's field view), and deploy as a public-facing fleet dashboard. The 6-job system should map to Expert Room persona roles.
