# Casting-Call GPU — Voice Signature Distance Engine

**Repo #83 · May 9, 2026**

## What It Is

The mathematical engine behind the Casting-Call theory. Computes signature distance matrices, voice spline interpolation, and model clustering — with GPU acceleration (cupy-cuda12x, torch) and graceful CPU fallback using numpy/scipy. Takes a directory of voice signature JSON files and outputs distance matrices, cluster assignments, and interpolated signatures.

## Fleet Relevance

The fleet needs to match tasks to models. That's what Casting-Call does. Each model (LLM, small model, embedding, vision) has an anchor-point signature — a fixed set of points in embedding space that define its "voice." The GPU engine computes distances between signatures, clusters models by similarity, and interpolates between them when no single model is perfect. This is how the fleet routes tasks without hardcoded rules.

## Architecture

`cast_gpu.py` is the core: `matrix` subcommand computes pairwise distances, `cluster` groups by k-means or DBSCAN, `pipeline` runs the full chain. `insight_engine.py` provides the mathematical framework (anchor points, spline intermediates, distance metrics). `insight_cli.py` offers interactive analysis. `signature_matrix.json` stores known model profiles. Tests validate against reference implementations on CPU.

## Why It Matters

Hardcoded model routing doesn't scale. Casting-Call GPU makes routing a geometric problem: place models as points in signature space, measure distances to tasks, pick the nearest. When no model is close enough, interpolate. This is the runtime that powers the Casting-Call MCP server's recommendations, computing distances that would take seconds on CPU in milliseconds on GPU.
