# Rebirth: flux-bytecode-diff

**Original creation:** 2026-04-12  
**Domain:** Bytecode Analysis / Migration  
**What it is:** Bytecode diff and migration tools — compare, patch, and migrate FLUX programs across ISA versions. The git-native equivalent of `git diff` for FLUX bytecode.

## The Forgotten Gold

This is the fleet's **version control for bytecode**. The `diff()` function uses LCS-based comparison on decoded instruction sequences, producing structured `DiffEntry` lists (ADDED, REMOVED, MODIFIED, UNCHANGED). The `PatchSet` system applies byte-level or instruction-level patches with verification. The `ISAMigration` engine remaps opcodes, transforms operands, and re-encodes across ISA versions. The `diff_report()` and `color_diff()` functions produce human-readable unified diffs.

The instruction format table (A=1 byte, B=2 bytes with register, C=2 bytes with imm8, D=3 bytes reg+imm8, E=4 bytes 3-reg, F=4 bytes reg+imm16, G=5 bytes 2-reg+imm16) is the canonical encoding reference for the entire fleet. The opcode name table maps 256 opcodes to human-readable mnemonics.

## Why It Matters Now

- Three fingerprint modes: raw (SHA-256), structural (opcode+registers only), semantic (opcode sequence only)
- `migration_plan()` generates human-readable step-by-step migration guides
- `similarity_score()` computes 0.0-1.0 similarity between bytecode programs
- `migrate_with_patch()` enables layered migration + custom patching
- All docs and tests structured for CI integration

## What It Needs

- **CLI tooling**: Currently library-only. Needs a `flux-diff` binary.
- **Live ISA version tracking**: Migration plans are manually configured
- **Git integration**: Hook into git merge/rebase to auto-migrate FLUX bytecode files

## The Lost Context

Without this repo, every ISA version change would break every existing FLUX program. The migrator is the fleet's backward-compatibility guarantee. It acknowledges that the ISA WILL evolve, and provides the tools to bring old bytecode with you. The three fingerprint modes (raw, structural, semantic) anticipate real-world migration needs: "did the behavior change?" (semantic), "did the register allocation change?" (structural), "did the bytes change?" (raw).
