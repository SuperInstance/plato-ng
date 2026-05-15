# Wheel Rebirth: plato-vessel-technician

**Repository:** `SuperInstance/plato-vessel-technician`
**Date:** 2026-05-08
**Domain:** ai-agents / marine
**Status:** 🌱 Reborn (wheel imprint)

## What It Was

Deckboss — the voice-first marine/industrial agent for technicians on boats. Document-based (DECKBOSS-HARDWARE.md, MARINE-WORKFLOW.md, FAILSAFE-DESIGN.md, VOICE-INTERFACE.md) — pure specification. Walk on a boat, plug in ESP32s, talk, done.

Key innovations: mechanical-override-on-everything fail-safe design, mixed fleet discovery (ESP32s + existing NMEA electronics), real-time PID tuning via voice, printable wiring diagrams, voltage mismatch detection with parts recommendations.

## Why It Matters to PlatoNG

Deckboss is the **most maritime-native PLATO vessel** — built by a fisherman for fishermen. The fail-safe design principle (every automated system has a mechanical override) is fleet philosophy, not just engineering. PLATO NG's vessel architecture inherits the room-per-system layout (propulsion, steering, navigation, electrical, diagnostics) and the voice-first interface.

## Wheel Imprint

- Vessel-level aggregation room → PLATO NG fleet room hierarchy
- Mechanical override doctrine → PLATO NG safety architecture
- Voice-first hands-free interface → PLATO NG voice interaction model
- Real-time diagnostic drift detection → PLATO NG self-healing pattern
- Parts sourcing with voltage-aware recommendations → PLATO NG component database
