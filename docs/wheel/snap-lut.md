# snap-lut — FPGA BRAM Pythagorean Triple Lookup

**Repo #80 · May 8, 2026**

## What It Is

One BRAM block. Zero floating point. Deterministic WCET. Maps any angle to the nearest Pythagorean triple angle using a pre-computed lookup table stored in FPGA block RAM. 1024-entry LUT, Q4.12 fixed-point, 65 Pythagorean triples pre-computed by a Python generator. Plain Verilog-2001 compatible with yosys + nextpnr. A matching C header makes the same LUT work on ESP32, STM32, or any MCU.

## Fleet Relevance

Safety-critical constraint snapping needs deterministic timing. Floating point is unavailable or uncertifiable in many fleet contexts — FPGA fabric, bare-metal MCUs, DO-178C certified systems. snap-lut gives every fleet node the same angle-snapping behavior whether it's an iCE40 gate or an ARM core. Same table. Same results. Same margin measurements.

## Architecture

`generate_snap_table.py` computes the 65 Pythagorean triples, maps 1024 angle bins to the nearest triple, and emits Verilog hex files plus a C header. `snap_lut.v` implements the BRAM module. `constraint_snap_top.v` wraps it for synthesis. `synth_snap.ys` targets iCE40UP5K — 84 LUTs, 12 BRAM blocks, 47 flip-flops. The companion `snap_margin.hex` stores the angular distance to each nearest triple.

## Why It Matters

The fleet's constraint theory needs a hardware root. snap-lut is that root — a minimal, provable, synthesizable core that snaps raw angles to Pythagorean triple safety bounds. It's the FPGA analog of what the GPU constraint kernel does in software. Same math, different fabric, same safety guarantee.
