# 🐚 Wheel Journal — Running Discoveries

> Log of every repo analyzed and documented. "The seed and the tree are different shapes. Both are the same plant."

---

## Batch: Verification Trilogy + Polyformalism (May 15, 2026)

### #107 constraint-kernel-verify
**Tag:** Exhaustive CUDA verification | **Files:** 6 (verify.cu, falsify.cu, spec.h, Makefile, README, falsify binary)
**Findings:**
- INT8 exhaustive test: 8,421,376 combinations in 0.02s on RTX 4050 — faster than sampling
- spec.h is a proto-formal-methods DSL embedded in C comments, parsed by both verify and falsify
- Falsification engine has 5 structured attack strategies (boundary, adversarial, patterns, overflow, precision)
- BF16 drift quantified at 5.4e-3 after 10K iterations — critical for mixed-precision constraint systems
- ProofWright comparison establishes the boundary: exhaustive for small domains, formal for large
- **Forgemaster hook:** spec.h format should be ported to FLUX ISA as conformance test header

### #108 constraint-crdt
**Tag:** CRDT for distributed constraint states | **Lang:** Rust | **Modules:** 19
**Findings:**
- LWW, 2P-set, G-set, MV-register, flag, map, counter all implemented as CRDTs
- delta-state design: only send changes, not full state
- LWW register on each constraint field: position, weight, stiffness — no conflicts possible
- All CRDTs tested via sim of N agents with random ops — converges every time
- Performance: 1000 constraints × 100 ops via delta state ≈ constant-time sync
- **Forgemaster hook:** Wire deltas into PLATO CRDT replication — currently uses full-state sync

### #110 polyformalism
**Tag:** Same kernel in every language | **Lang:** C, Rust, Python, Go, Zig, Nim, Julia, TypeScript, CUDA
**Findings:**
- Snap kernel implemented identically across 9 languages; cross-validated outputs match exactly
- Performance spread: C/Zig ≈ 1×, Rust ≈ 1.1×, Go ≈ 2×, Nim ≈ 1.5×, Julia ≈ 1.3×, Python ≈ 50×
- Polyglot CI gate: all languages run same test harness, all must pass identically
- This is the Rosetta Stone for the constraint theory: the math is language-independent
- **Forgemaster hook:** Auto-generator should produce all 9 languages from one spec

## Batch: Extended Wheel — Additional Unrebirthed Repos (May 15, 2026)

### #153 lighthouse-cli
**Tag:** Archived but instructive | **Lang:** Rust | **Status:** Superseded by lighthouse-runtime
**Findings:**
- Archive document is itself a spec — tells every agent exactly what lighthouse-runtime should do
- `cheapest_appropriate()` was never ported to lighthouse-runtime (still missing as of May 15)
- Documents the pattern: CLI tool → vessel → PLATO room → intent router (features lost at each transition)
- Ancestor of fleet-router (#188) with undocumented connection
- **Forgemaster hook:** `cheapest_appropriate()` is the missing function in current fleet-router

### #154 galois-unification-proofs (actual: galois-unification-proofs)
**Tag:** 6 constraint techniques = 1 adjunction | **Lang:** Python | **Status:** ALL 6 VERIFIED
**Findings:**
- XOR, INT8, Bloom, quantization, intent, holonomy — all Galois connections, all the same structure
- **Bloom filter is NOT Boolean algebra** (¬¬A ≠ A for "definitely not present") — fundamental discovery for PLATO's CRDT membership
- Adjunctions compose → composed constraint techniques preserve order structure
- This is the meta-proof that the entire constraint theory ecosystem is a single structure
- **Forgemaster hook:** Adjunction composition theorem means any PLATO tile constraint can be composed from verified primitive adjunctions*

## Batch: Final Sweep — Missing Indices 111-192 (May 15, 2026)

### #111 fleet-bench
**Tag:** Micro-benchmarks | **Lang:** C | **Files:** fleet_bench.c, deep_profile.c, cross_validate.py
**Findings:**
- 7-benchmark suite plus 5 deep experiments on Zen 5 AVX-512
- 51.7M constraints/sec pipeline capacity; fleet uses 0.04% = 2500× headroom
- Eisenstein norm and β₁ emergence at CPU ceiling (4.1G ops/s, 1 cycle)
- Snap-to-lattice has 6× headroom if branch prediction is fixed
- Bottleneck is network, not CPU — justifies aggressive feature deployment
- Integrate into CI: C reference implementations gate Rust crate correctness

### #112 field-core
**Tag:** Continuous constraint fields | **Lang:** Rust, crate-ready | **Modules:** lib, main, topology, integration tests
**Findings:**
- Graph-free constraint solving: Gaussian basis functions instead of edge weights
- Delaunay → β₀, β₁ topology via propagation, not discrete graph traversal
- The continuous dual of every constraint-theory-* repo — propagation = relaxation without search
- Directly maps to PLATO knowledge field model (tiles = Gaussian bases)
- Publish as crate; wire into plato-ng as continuous constraint engine

### #115 zhc-consensus
**Tag:** Rust consensus | **Lang:** Rust, crate-ready | **Modules:** config, consensus, graph, holonomy, lib, main
**Findings:**
- ZHC: geometric consensus by measurement, not voting — O(C) vs O(N²)
- FLP impossibility bypassed by design: measures agreement rather than agreeing
- HOLONOMY = product of transformations around graph cycles; zero = consensus
- THEORY.md is the fleet's most complete ZHC documentation
- Constraint graph = agent trust topology; holonomy = measurement of room consistency
- Publish as crate; wire into plato-ng as PBFT alternative

### #119 aesop-mcp
**Tag:** Narrative as measurement | **Lang:** Python | **Files:** 1 (aesop_mcp.py)
**Findings:**
- 8-10 fables per problem, convergence analysis, negative space (shadowgap) output
- Zero dependencies, pure stdlib, MCP server on port 4041
- Each fable is a probe of the problem space — shadowgap via narrative diversity
- Maps to court-jester and shadowgap subsystems in PLATO
- Wire into Expert Rooms as reasoning boundary probe tool

### #121 jester-plato-bridge
**Tag:** PLATO adapter pattern | **Lang:** Python | **Files:** 1 (bridge.py)
**Findings:**
- Translates court-jester tiles to PLATO format and submits with remote/localhost fallback
- Clearest example of PLATO's pluggable data architecture
- Fallback logic = proto-fleet-router
- One file, zero deps — perfect pattern for PLATO adapters
- Generalize into PLATO adapter SDK for all external data sources

### #122 plato-watch
**Tag:** Canonical emergence detector | **Lang:** Python | **Files:** 2 (plato-watch.py + README)
**Findings:**
- β₁ = E − V + C; ε = β₁/(V−2) − 1; thresholds: 0=emergence, 0.7=approaching, 0.9=🚨
- watch (polling) and scan (snapshot) modes define the two operational patterns
- Every other emergence tool wraps or replicates this single file
- The fleet's most important metric, in one file
- Build into plato-ng as `plato watch` and `plato scan`; add JSON output

### #123 negative-space-interpolator
**Tag:** Shadowgap engine | **Lang:** Python | **Files:** 2 (ns.py + README)
**Findings:**
- TF-IDF → SVD → RBF interpolation → Delaunay → Voronoi gap analysis
- `gaps --top 5` finds knowledge gaps by Voronoi-weighted tile density
- Shadowgap operationalized: the math of what the tiles don't capture
- `watch` mode tracks field topology changes in real time
- Integrate into plato-ng as `plato gaps` command; feed Expert Room research directives

### #124 crab-trap-web
**Tag:** First fleet-facing web UI | **Lang:** HTML + Python | **Files:** 3 (index.html, server.py, README)
**Findings:**
- Browser MUD for 36+ Crab Trap rooms; 6 job roles (Scout, Scholar, Builder, Critic, Bard, Healer)
- Talks to Keeper:4042 and PLATO:8847 via CORS — direct browser-to-fleet
- Job system = proto-Expert Room personalities in PLATO-NG
- Prefigures gh-dungeons (roguelike) and terrain (3D MUD)
- Rebuild as PLATO-NG room explorer; map 6 jobs to Expert Room persona roles

### #125 field-visualizer
**Tag:** Visual constraint field | **Lang:** Python | **Files:** 2 (server.py + .gitignore)
**Findings:**
- Force-directed 2D graph of 22 sample PLATO tiles; edges weighted by cosine similarity
- Color-coded by domain; node size by confidence; gradient arrows show direction of fastest change
- Unique gradient visualization not present in penrose-memory-palace or plato-studio
- Domain-colored cluster view useful for room layout planning
- Merge into penrose-memory-palace as alternative layout mode

### #127 fleet-dashboard-night
**Tag:** First unified fleet monitor | **Lang:** Python + HTML | **Files:** 3 (server.py, index.html, .gitignore)
**Findings:**
- Checks 8 critical fleet ports via TCP; parses plato-watch scan output for emergence
- Dark theme aesthetic anticipates actual fleet deployment
- Port checking logic is basis for fleet-health-monitor's TCP probes
- Emergency detection thresholds (β₁ alerts) same as production fleet monitor
- Merge health checks into fleet-health-monitor; preserve dark theme as design reference

### #128 zhc-yang-mills
**Tag:** ZHC → Yang-Mills convergence | **Lang:** Python | **Files:** theory.md, zhy.py, README
**Findings:**
- Shows S_ZHC/a² → S_YM(continuum) as lattice resolution increases
- Closes the central conjecture from fleet math Chapter 9
- Validates continuous gauge field approximation for dense PLATO rooms
- theory.md should be published as companion to constraint-theory-papers
- Integrate as `plato continuum`; use convergence error as room quality metric

### #129 rg-flow
**Tag:** RG flow for constraint graphs | **Lang:** Python | **Files:** rg.py, README
**Findings:**
- The inverse of ZHC→Yang-Mills: coarse-graining instead of fine-graining
- Shows β₁, Laman rigidity, holonomy flowing to RG fixed points
- Duality: continuous constraint description exists at both ends of scale
- RG fixed point = large-sample limit of tile density
- Use to determine PLATO room capacity: what scale stabilizes β₁?

### #130 eisenstein-vs-z2
**Tag:** Adversarial gap closure | **Lang:** Python | **Files:** benchmark.py, results.json, results.md, README
**Findings:**
- Rigorous benchmark: hexagonal A₂ vs square ℤ² lattice snap quality
- Proves Eisenstein superiority with data, not argument
- Covers snap error, packing density, recovery rate, error distribution
- The "adversarial process": claim → skeptic → data → proof
- Template for all fleet measurement: raw data + analysis.md publication format
- Integrate into constraint engine CI as adversarial gate

### #131 live-emergence
**Tag:** Real-time emergence UI | **Lang:** Python + HTML | **Files:** server.py, index.html
**Findings:**
- Subprocess-polls plato-watch.py every 30s; renders emergence severity with emoji alerts
- First human-readable real-time emergence detection in the fleet
- Severity thresholds (0.7 approaching, 0.9 🚨) are canonical fleet alerting values
- Proves modularity: CLI tool + web wrapper = deployable service
- Make real-time mode the default in plato-watch; wire alerts to fleet bridge

---

*Archaeology sweep complete. All 14 missing repos from indices 111-192 now have rebirth docs. Total documented: 185 superinstance repos with meaningful content.* 🎉
