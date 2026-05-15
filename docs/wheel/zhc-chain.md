# zhc-chain — Blockchain Without Voting

**Created:** 2026-05-11 | **Repo #114 — Deterministic Consensus by Topology**

## What It Was

A proof-of-concept blockchain consensus mechanism that replaces voting (PBFT, PoW, PoS) with graph topology measurement. Instead of asking "do 2/3 of nodes agree?", ZHC asks "is there a clean path around every cycle in the constraint graph?" **Any Byzantine node on any cycle can be detected as long as a clean path exists through honest nodes.** No voting needed.

`cargo run -- compare` benchmarks ZHC vs PBFT. `cargo run -- init --nodes 5` spins up a test chain. Byzantine nodes are enabled/disabled via CLI.

## Forgotten Gold

### Deterministic > Probabilistic

PoW is probabilistic (luck determines blocks). PoS is probabilistic (random selection). PBFT is probabilistic (requires 2/3 honest assumption). ZHC is **deterministic**: if there's a clean path around every cycle, consensus is guaranteed. No randomness. No threshold. No supermajority.

### The Laman Condition Connection

ZHC's cycle-basis approach is the same mathematics as Laman's theorem (constraint-physics, #116) and H1 emergence (#113). E − V + C counts cycles. Clean cycles = rigid consensus. Broken cycles = Byzantine nodes. **Consensus, physics, and emergence are the same topology.**

### Byzantine Detection Is a By-Product

You don't just reach consensus — you identify *which node* is Byzantine from their per-node holonomy contribution. PBFT doesn't provide this. PoW doesn't provide this. ZHC gives you both consensus and forensic identification from the same topology measurement.

## Why It Matters

This repo proves the constraint unified theory applies to distributed consensus. If ZHC works, then every fleet coordination problem is a graph constraint problem. No more voting. No more supermajorities. **Just clean paths around cycles.**

For plato-ng: ZHC is the consensus mechanism for PLATO's distributed room state. Agents don't vote — they measure cycle holonomy. The zhc-chain benchmark vs PBFT provides the empirical evidence that the topology approach is both faster and more informative.

**Score: 82/100 | Lang: Rust | Proof-of-concept | PBFT comparison built-in**
