# ⚡ Fleet Bench (Index 111)

> *51.7M constraints/sec. Using 0.04%.*

## Original Concept

Micro-benchmarks and cache/branch analysis of every published Cocapn fleet crate. Runs on AMD Ryzen AI 9 HX 370 (Zen 5, AVX-512). Measures 7 operations (Eisenstein norm, snap-to-lattice, Bloom merge, tile hash, folding stage, voice leading, β₁ emergence) plus 5 deep experiments (magnitude, cache hierarchy, branch prediction, convergence, theoretical limits). Python cross-validation.

## Forgotten Gold

**The 2500× headroom finding.** "The fleet is using 0.04% of available throughput" — this is a critical systems insight. Eisenstein norm and β₁ emergence are at CPU ceiling (4.1G ops/s, 1 cycle each). Snap-to-lattice has 6× headroom if branch prediction is fixed. The full pipeline bottleneck is network, not CPU. Results from deep_profile.txt and fleet_bench.txt provide raw data.

## PLATO Connection

Direct measurement of PLATO's throughput margins. The fleet_bench.c benchmarks test the exact operations PLATO uses (tile hash, fold, Bloom merge). The cross_validate.py ensures Rust crate correctness against C reference implementations. The 2500× headroom justifies aggressive feature deployment without fear of performance regression.

## Revival Proposal

Integrate fleet_bench into CI. Run on every Rust crate publish. The cross_validate.py should gate releases — if the C and Rust implementations disagree, the release fails. Publish the benchmark as a standalone crate for customers to verify throughput claims.
