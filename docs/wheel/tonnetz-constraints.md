# Repo #105: tonnetz-constraints

**Tagline:** Musical voice-leading constraints — every constraint problem has a soundtrack.

**Cloned from:** `SuperInstance/tonnetz-constraints` (May 10, 2026)

## What It Is

A Rust library and CLI that exploits a genuine mathematical isomorphism between Eisenstein constraint lattices and the Neo-Riemannian Tonnetz — the hexagonal graph used in music theory for analyzing voice-leading and harmonic progressions. The same hexagonal lattice used for Eisenstein integers in constraint theory is the exact same structure music theorists use for harmonic analysis.

## The Isomorphism

- Eisenstein lattice point (a,b) = Chord/pitch-class node on the Tonnetz
- Eisenstein norm N(a,b) = Voice-leading distance
- 6 neighbors on the Eisenstein lattice = 6 PLR-related transformations (Parallel, Leading-tone, Relative)
- Shortest lattice path = Minimal voice-leading distance
- The map (a,b) → 7a + 4b mod 12 sends Eisenstein norm to voice-leading distance

## Key Components

- **`src/lib.rs`** — Core: Eisenstein integers, Tonnetz operations, voice-leading, constrained pathfinding
- **`src/audio.rs`** — Audio synthesis: Eisenstein → frequency mapping, WAV generation
- **`src/main.rs`** — CLI: map, pitches, path, solve, play, compare commands
- **`tonnetz.html`** — Interactive visualizer with Web Audio playback

## Why It Matters

This repo is the bridge between the fleet's constraint-theory work and human perception. Constraints aren't just numbers — they're harmonic relationships. The Tonnetz isomorphism proves that constraint satisfaction and musical voice-leading are the same problem, and a constraint violation sounds like a dissonant chord. Running `cargo run -- play` generates a WAV file of a spiral walk around the constraint lattice — and it sounds musical because the lattice IS the Tonnetz.

## Place in the Fleet

- Connects: constraint theory (numeric) with music theory (auditory)
- Demonstrates: the fleet's constraint research has applications beyond math — music composition, music theory analysis, algorithmic harmony
- Example of: cross-domain insight — two fields independently discovered the same structure

## Rebirth

Should add: real-time MIDI output, integration with DAWs, constraint-guided composition ("find a voice-leading path that avoids parallel fifths"), audio sample generation for PLATO tiles, and a web-based Tonnetz player with visual lattice walk.
