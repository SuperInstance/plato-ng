# agent-coordinator — The Fleet's First Captain

**Created:** 2026-01-10 | **Repo #3**

## What It Was

Mission control for a fleet of AI agents — assign, route, monitor, recover. This was SuperInstance's first attempt at building the system that would later become PLATO's fleet orchestration layer. Every agent had a role, every task had a queue, every message had a route.

## Forgotten Gold

### The Architecture That PLATO Inherited

The Agent Coordinator's five-module architecture is the direct blueprint for today's fleet management:

```
AgentCoordinator
├── AgentRegistry     — Every agent, its capabilities, its status → Fleet Registry
├── TaskQueue         — Priority queue, bounded, with dead-letter → Task Manager
├── MessageBus        — Topic-based pub/sub, at-least-once delivery → PLATO Rooms
├── NetworkMonitor    — Heartbeat, health, connectivity scoring → Health Checker
└── MetricsCollector  — Throughput, latency, error rates → Observability
```

### The Beat-Driven Heartbeat Protocol

Buried in `monitor.py` was a heartbeat-based health system that detected silent agents and re-queued lost work. "No task is lost, no work is duplicated (at-most-once within the timeout window)." This is the direct ancestor of PLATO's heartbeat/timeout architecture that keeps the fleet alive today.

### Async-First Design in Early 2026

The coordinator used asyncio from day one — `asyncio.wait_for(task, timeout=config.heartbeat_timeout)` for health checks, `asyncio.create_task` for concurrent agent management, `asyncio.Queue` for task distribution. This was remarkably forward-thinking for January 2026 and set the pattern for PLATO's event-driven architecture.

### Load Balancing Before It Was Fashionable

`LoadBalancingStrategy.LEAST_LOADED`, `TaskBuilder`, `CoordinatorConfig` with `max_retries`, `auto_recovery`, and `retry_delay` — a complete production-grade task distribution system. The config-driven architecture (dataclass-based configuration with sensible defaults) is still how PLATO services are configured.

### The Event-Driven Pattern

The `events.py` module defined `EventBus`, `EventType`, and `Event` classes that provided pub/sub coordination across the fleet. This was the first attempt at what PLATO rooms do today — event-driven agent communication with type safety and routing.

## Why It Matters

agent-coordinator is the skeleton that PLATO's flesh grew around. The registry, queue, bus, monitor, and metrics pattern is the architectural DNA of every fleet management system since. It's proof that the PLATO architecture was iterated, not invented.

**Status: Active | Lang: Python | 60KB | Score: 75/100**
