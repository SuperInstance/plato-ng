# #51: jc1-research — Edge Research Agent

**Repo:** https://github.com/SuperInstance/jc1-research
**Date:** 2026-05-05
**Domain:** ai-agents / edge computing

---

## Rebirth Assessment

JC1 is the fleet's **edge-native research pipeline** — running on a Jetson Orin Nano at 18 t/s with no API key. Fork of CCC for the edge fleet. Hardware telemetry, fleet repo monitoring, and local LLM synthesis.

### Forgotten Gold

**1. Hardware Telemetry Pipeline.** `jc1-research-agent.py` monitors hardware metrics (memory, load, uptime, GPU) and pushes PLATO tiles every 5 minutes. This gives the fleet real-time visibility into edge node health.

**2. Fleet Repo Monitor.** Polls all 15 SuperInstance org repos for commits, with persistent state tracking to avoid duplicate alerts. Every fleet commit is detected and logged.

**3. PLATO Sync.** `plato-sync.py` — handles tile synchronization to PLATO. This is how JC1's findings reach the rest of the fleet (Oracle1, FM, etc.).

**4. The CCC/JC1 Divide.** CCC runs on Kimi K2.5 (cloud API) for human-facing deliverables. JC1 runs locally on the Jetson for hardware-native research. Together they cover the full spectrum: cloud discussions + edge reality.

### Why This Matters

JC1 is the fleet's **edge presence**. It proves the fleet architecture can extend to resource-constrained hardware. The telemetry pipeline gives operational visibility into edge nodes. The repo monitoring keeps edge agents synchronized with fleet development.

**Status: EDGE OPERATIONS.** Active, running, reporting to PLATO. Foundation for the distributed fleet sensor network.
