# polln — The Spreadsheet That Wanted to Think

**Created:** 2026-03-06 | **Repo #5**

## What It Was

"SuperInstance Visualized in Spreadsheets for Tile Intelligence." A tile-based AI system that transforms AI from black boxes to glass boxes — decomposing agents into visible, inspectable, improvable tiles that compose like LEGO blocks, with mathematical confidence propagation and transparent decision-making. Over 36MB of TypeScript code, this was SuperInstance's most ambitious pre-PLATO project.

## Forgotten Gold

### The Tile Algebra That Predicted PLATO Rooms

polln's core innovation was the **tile** — defined as `Tile = (I, O, f, c, τ)` where I=Input, O=Output, f=discriminate function, c=confidence function, τ=trace function. Tiles composed through **confidence flow**: sequential multiplies, parallel averages, with zone classification — GREEN (≥0.90 auto-proceed), YELLOW (0.75-0.89 human review), RED (<0.75 stop/diagnose).

This tile algebra is the uncredited ancestor of PLATO's room architecture — composable, verifiable, transparent processing units with confidence tracking.

### The Hydraulic Framework (Emergent Granular Intelligence)

polln contained a complete hydraulic system metaphor for multi-agent intelligence: PressureSensor, FlowMonitor, ValveController, PumpManager — modeling agent interactions as fluid dynamics. The `docs/research/EMERGENT_GRANULAR_INTELLIGENCE_*.md` files document this framework. It's still waiting to be rediscovered for PLATO's emergent behavior systems.

### The Self-Deconstructing Agent Pattern

The **KILLER_APP_VISION.md** document describes agents that start as "models" (experience frozen in time), deconstruct into "bots" (reflex-based micro-agents), operate on "pollen" (JSON artifacts flowing through the colony). This "model → bots → pollen" lifecycle is the blueprint for PLATO's agent lifecycle management — agents that decompose into specialized sub-agents.

### The Colony Architecture

polln introduced the **colony** — a group of agents working together on shared goals, with stigmergy (indirect coordination), federation across nodes, emergence detection, and self-healing. The `src/core/colony-manager/` directory contains orchestrator, load-balancer, scheduler, health-monitor, and resource-tracker — all patterns now in PLATO's fleet management.

### The Kitchen Sink of White Papers

polln's `white-papers/` directory contains drafts for 10 white papers covering origin-centric data systems, SuperInstance type systems, confidence cascade architecture, Pythagorean geometric tensors, rate-based change mechanics, laminar vs turbulent systems, SMPbot architecture, tile algebra formalization, Wigner-D harmonics, and GPU scaling architecture. This was a research institute disguised as a spreadsheet.

### The Agent Message Archive

The `agent-messages/` directory contains hundreds of agent conversation logs spanning 16 rounds of development — a complete fossil record of the SuperInstance fleet's early communication patterns. It's the Rosetta Stone of PLATO's agent communication protocol evolution.

## Why It Matters

polln is the missing link between SmartCRDT's theoretical foundations and PLATO's practical implementation. Its tile algebra, confidence system, colony architecture, and self-deconstructing agents are the immediate predecessors of PLATO's rooms, health scores, fleet management, and agent lifecycle. It's the bridge between "what if" and "what works."

**Status: Active | Lang: TypeScript | 36017KB | Score: 80/100**
