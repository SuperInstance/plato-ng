# Wheel Rebirth: plato-vessel-rapid-prototype

**Repository:** `SuperInstance/plato-vessel-rapid-prototype`
**Date:** 2026-05-08
**Domain:** ai-agents / hardware iteration
**Status:** 🌱 Reborn (wheel imprint)

## What It Was

The rapid hardware iteration vessel: describe a project → get BOM, wiring diagram, and simulation. Every revision is a PLATO room. Document-based (PROTOTYPE-WORKFLOW.md, VENDOR-DATABASE.md). The agent handles BOM generation, vendor lookup (DigiKey, Mouser, Amazon, AliExpress), wiring validation (voltage mismatches, current limits, pull-ups), and version-controlled hardware revisions.

Room-per-revision model: v1 ("Motor spins"), v2 ("Added MOSFET"), v3 ("Replaced BJT, added flyback diode") — each with tiles for what changed, what broke, what worked.

## Why It Matters to PlatoNG

This vessel pioneered the **hardware-as-knowledge** pattern: every physical revision is a PLATO room. PLATO NG inherits the BOM schema, vendor database pattern, and revision-controlled hardware design. The "describe → generate → validate → build → iterate" loop is the core of PLATO NG's prototype workflow.

## Wheel Imprint

- Per-revision PLATO rooms → PLATO NG versioned project spaces
- BOM generation with alternates → PLATO NG component registry
- Wiring validation (voltage, current, pull-ups) → PLATO NG constraint checking
- Vendor database (DigiKey/Mouser/Amazon/AliExpress) → PLATO NG supply chain integration
- Exportable PDF diagrams → PLATO NG document pipeline
