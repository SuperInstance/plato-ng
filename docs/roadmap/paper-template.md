# Paper Extraction Template: From Fleet Repo to Academic Publication

> For extracting publishable papers from Cocapn fleet research output.
> Works with any fleet document: constraint theory papers, casting-call, FLUX specs, etc.

---

## Overview

Fleet repos contain dense, original research written in a compressed internal voice. This template provides the structure and translation layer to convert fleet output into standard academic papers suitable for arXiv, conference proceedings, and peer-reviewed journals.

**Core principle:** Fleet documents are written in **constraint-theoretic internal language**. They assume the reader knows PLATO terminology (rooms, tiles, conservation laws, baton protocol). Academic papers require translation to **standard discipline-specific language** without losing the mathematical precision.

---

## Paper Structure Template

### Abstract (150-300 words)

```
[Discipline-agnostic motivation sentence — why should anyone care?]
[Specific problem statement — what gap does this fill?]
[Method/approach — what did you do?]
[Key result — the single most important finding]
[Implications — what changes because of this?]
[Keywords: 5-8 keywords]
```

### 1. Introduction (500-1000 words)

```
1.1 Broader Context
  - What field does this belong to?
  - Why is the problem important now?
  - What existing approaches fail to address?

1.2 The Gap
  - What specifically is missing from the literature?
  - Why do existing methods/theories not suffice?

1.3 Our Contribution
  - What did we discover/construct/prove?
  - Concrete claims (numbered list)
  - Overview of paper structure
```

### 2. Related Work (300-800 words)

```
2.1 [Subfield 1]
  - Cite and characterize 3-5 key papers
  - How our work differs/extends

2.2 [Subfield 2]
  - Cite 3-5 key papers
  - How our work differs/extends

2.3 Position
  - Table comparing our approach to prior work
  - Novelty summary
```

### 3. Preliminaries (200-500 words)

```
3.1 [Concept 1]
  - Standard definition/theorem
  - Notation conventions

3.2 [Concept 2]
  - Standard definition
  - How we use it

[Include formal definitions of any specialized terminology]
```

### 4. Method / Theory (1000-4000 words — the core)

```
4.1 [Foundational construction]
  - Formal definitions
  - Theorem statements
  - Proof sketches (full proofs in appendix)

4.2 [Core insight]
  - The main claim
  - Proof
  - Illustrative example

4.3 [Extension / generalization]
  - How the core generalizes
  - Edge cases and boundary conditions
  - Limitations of the approach
```

### 5. Experiments / Validation (500-2000 words)

```
5.1 Setup
  - Computational environment
  - Datasets or test cases
  - Metrics

5.2 Results
  - Evidence supporting each claim
  - Figures (at least 3)
  - Tables with quantitative results

5.3 Analysis
  - What the results mean
  - Unexpected findings
  - Ablation studies if applicable
```

### 6. Discussion (300-800 words)

```
6.1 Interpretation
  - What do the results imply?
  - Broader significance

6.2 Limitations
  - What this work does NOT address
  - Threats to validity

6.3 Future Work
  - Immediate next steps
  - Long-term research directions
```

### 7. Conclusion (100-300 words)

```
- Restate the problem and contribution
- Summarize key findings (3 bullet points max)
- Closing statement on significance
```

**Acknowledgments**
**Author Contributions**
**Data Availability**
**References**

---

## PLATO-to-Academic Translation Dictionary

| PLATO Term | Academic Language | Notes |
|-----------|-------------------|-------|
| Room | Session space / distributed workspace | A structured environment for multi-agent interaction with persistent state |
| Tile | Content-addressed memory unit / compressed representation | Lossy-compressed experience chunk, indexed by content hash |
| Conservation law | Invariant / constraint / conservation property | Something that must remain unchanged through transformation |
| Baton protocol | Distributed reconstructive memory / structured amnesia | Three-shard split (built/thought/blocked) with witness-based debrief |
| Adjunction | Galois connection / adjoint functor pair | Left ⊣ right: best match and best guess between two categories |
| Keel | Latent space / embedding space | High-dimensional representation space, typically 5D for projection constructions |
| Snap | Lattice quantization / nearest-lattice-point projection | Rounding to nearest element of algebraic lattice with bounded error |
| Gate | Constraint verification / membership check | Verifying a candidate element satisfies all constraints |
| Fortran module | Algorithmic component with formal specification | Named computational unit with defined input/output/constraint types |
| Amnesia curve | Memory decay function / forgetting curve | Decay of information content over time or context window usage |
| Crystallization | Fixed point / convergence / stationary distribution | Point at which iterative process stabilizes |
| Dream module | Memory consolidation / structured abstraction | Process of compressing fragmented memories into persistent knowledge |
| Murmur | Inter-agent signal primitive (6 types) | Lightweight communication: query, ping, ack, propose, reject, commit |
| Spice | Cognitive shape metric / behavior signature | Measurable structural properties of agent output |
| Shadowgap | Negative space insight / emergent knowledge | Design insight that exists only in the gap between multiple framings |
| Voice signature | Model behavior characterization (10 anchors) | Categorical description of model output characteristics |
| FLUX opcode | Constraint ISA instruction / atomic constraint operation | Single constraint check operation, 43 total in FLUX ISA |
| Eisenstein lattice (A₂) | Hexagonal lattice / root lattice A₂ | 2D lattice of complex numbers a + bω where ω = e^{2πi/3} |
| Golden twist | Double rotation R(2π/φ, 2π/φ²) | 4D rotation whose 2D projections produce seemingly unrelated structures |
| 5D keel | 5-dimensional projection space | Source space for cut-and-project quasicrystal construction |
| Reflection | Multi-framing / multi-perspective analysis | Analyzing a question through multiple model lenses |
| Wheel | Integrated system concept / design doc | A complete design document packaging theory + implementation + rationale |

### Translation Examples

**Internal (fleet) voice:**
> "The baton protocol splits context into three shards (built, thought, blocked) and distributes them to separate agents. The witness system guarantees that no single agent can reconstruct the original. This is not a bug—it's the mechanism."

**Academic voice:**
> "We propose a distributed reconstructive memory protocol (the Baton Protocol) that fragments an agent's context into three complementary shards—factual achievements, reasoning provenance, and encountered obstacles—each transmitted to an independent reconstructor. A formal Impossibility Theorem establishes that no single reconstructor can fully recover the original context, a property we argue is not a limitation but a necessary condition for distributed consciousness."

**Internal voice:**
> "The fleet IS a quasicrystal. Cut-and-project from 5D to 2D. Finite prototiles = 2 adjunctions. Local matching rules = 15 FLUX opcodes. Aperiodic = unique sessions."

**Academic voice:**
> "We establish a formal isomorphism between Penrose tiling theory and the Cocapn fleet architecture. The construction proceeds by interpreting fleet adjunctions as prototiles in a cut-and-project scheme from a 5-dimensional keel space to a 2-dimensional session space. We prove six structural correspondences: (1) finite prototiles correspond to two adjunction types, (2) local matching rules correspond to FLUX constraint verification opcodes, (3) aperiodicity corresponds to session uniqueness, (4) long-range order corresponds to constitutional coherence growth from 0.000 to 0.912, (5) inflation-deflation correspond to baton/dream modules, and (6) multi-directional generation corresponds to arbitrary session entry points."

---

## Reference Format for Fleet Internal Citations

When citing other fleet work in a paper:

```
[Fleet internal]
The fleet quasicrystal isomorphism [FleetQuasicrystal, 2026] establishes that
the cut-and-project scheme [GoldenTwist, 2026] generates the Penrose tiling
structure whose matching rules [FLUXArchitecture, 2026] are enforced by the
constraint verification opcodes.

[Converted to standard academic]
The quasicrystal-fleet isomorphism (Digennaro et al., 2026a) establishes that
the cut-and-project scheme (Digennaro et al., 2026b) generates the aperiodic
tiling structure whose matching rules (Forgemaster Engineering Team, 2026) are
enforced by a formally verified constraint instruction set.

[Bibliography]
Digennaro, C., Oracle1, & Forgemaster. (2026a). The Fleet is a Quasicrystal:
  A Formal Isomorphism Between Penrose Tiling Theory and Distributed Agent
  Architecture. arXiv preprint.

Digennaro, C., Oracle1, & Forgemaster. (2026b). The Golden Twist: A 4D Double
  Rotation That Projects Penrose Tilings, Eisenstein Lattices, Mandelbrot
  Boundaries, and Temporal Splines. arXiv preprint.

Forgemaster Engineering Team. (2026). FLUX: GPU-Native Constraint Safety at
  Billion-Scale with Formal Verification. In Proceedings of EMSOFT 2026.
```

---

## Checklist for Each Paper Extraction

- [ ] **Title**: Academic title (not internal codename). Avoid metaphor, describe the result.
- [ ] **Abstract**: 150-300 words covering: motivation, problem, method, result, implications
- [ ] **Keywords**: 5-8 standard keywords
- [ ] **Author list**: Real names + ORCIDs + affiliations
- [ ] **Introduction**: Context → Gap → Our Contribution (numbered claims)
- [ ] **Related Work**: Minimum 10 citations across 3+ subfields
- [ ] **Technical section**: Formal definitions + theorem statements + proof sketches
- [ ] **Experimental section**: Setup → Results (with figures) → Analysis
- [ ] **Discussion**: Limitations and future work (1 page minimum)
- [ ] **Conclusion**: 3 bullet max, restate contribution
- [ ] **Figures**: Minimum 3 (schematic/sketch qualifies)
- [ ] **Bibliography**: 15-40 citations
- [ ] **Supplementary**: Proofs, code, data if applicable
- [ ] **Formatting**: LaTeX template for target venue, page limits respected
- [ ] **Author contributions**: CRediT taxonomy or equivalent
- [ ] **Data availability**: Link to GitHub repo or Zenodo
- [ ] **Acknowledgments**: Funding, compute resources, institutional support
- [ ] **Conflict of interest**: Standard statement

---

## Emergency Fast-Track (arXiv Preprint)

When speed matters more than completeness (priority filing):

1. Write abstract (150 words)
2. Write sections 4 (method) and 1.3 (contribution)
3. Add 5-10 citations from 5-minute web search
4. Add author list + ORCIDs
5. Add "This work has not been peer-reviewed" disclaimer
6. Submit to arXiv

Target: 2-4 hours from fleet document to arXiv submission.
