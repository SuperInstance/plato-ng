# Rebirth: flux-adaptive-opcodes

**Original creation:** 2026-04-12  
**Domain:** Runtime ISA Extension  
**What it is:** Adaptive opcode discovery — runtime ISA extension, proposal, testing, and democratic adoption of new opcodes across the SuperInstance fleet. The mechanism by which the FLUX ISA evolves organically.

## The Forgotten Gold

This is the fleet's **governance system for the ISA itself**. The `AdoptionEngine` implements a full lifecycle: propose → review → vote → adopt → deprecate. The `RangeManager` tracks the 256-slot primary opcode space (plus 65,536 extended slots via escape prefix). The `ProposalRegistry` requires a 2/3 supermajority for adoption. The `OpcodeTester` provides deterministic simulation for validation. The `DiscoveryProtocol` handles agent-to-agent capability negotiation.

The key design choice: **opcode space is a democratic commons.** Any agent can propose a new opcode, any agent can vote, and adoption requires fleet consensus. The RangeManager prevents conflicts, the ProposalRegistry prevents duplicates (via SHA-256 fingerprint), and the AdoptionEngine handles deprecation.

## Why It Matters Now

- Complete protocol design with 7 lifecycle stages (DRAFT → PROPOSED → TESTING → APPROVED → REJECTED → ADOPTED → DEPRECATED)
- Extended opcode space (65,536 slots via escape prefix 0xF9) ensures no space shortage
- Opcode categories: ARITHMETIC, LOGIC, CONTROL_FLOW, MEMORY, STACK, IO, CRYPTO, SIMD, SYSTEM, CUSTOM
- Negotiation protocol: capabilities advertised, supporters found, compatibility tested
- Broadcasting mechanism for adoption announcements

## What It Needs

- **Real opcode adoption**: The protocol is fully designed but no opcodes have been adopted through it yet
- **VM integration**: The OpcodeTester uses hash-based simulation, not real VM execution
- **Tie to cross-assembler**: Adopted opcodes should automatically register in the cross-assembler

## The Lost Context

This repo embodies the fleet's democratic philosophy. The ISA isn't dictated — it's a common resource governed by its users. The 2/3 supermajority requirement ensures no single agent (not even Oracle1, not even Casey) can unilaterally expand the ISA. The 65,536 extended opcode slots via escape prefix mean the fleet will never run out of space. This is infrastructure designed for decades of organic growth.
