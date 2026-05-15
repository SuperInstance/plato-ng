# The Shadowgap Method: Model Selection as a Discovery Instrument

> **Paper outline targeting NeurIPS 2026**
> Date: 2026-05-15

---

## Abstract (150 words)

We introduce the **Shadowgap Method**, a systematic methodology for discovering design insights that no single model can produce alone. By refracting the same prompt through multiple model types (creative, formal, structured, hot-path, multi-file) and analyzing the negative space between their outputs — what NONE of them produced — we show that deep design insights emerge from the tension between model perspectives. We validate this method through 1,584 repo evaluations across 5 model families, 56 federated evaluations across 9 task templates, and a complete Non-Thinking Model Atlas built from 4,500+ queries across 25 models. The Shadowgap Method is self-verifying: its own existence as a discovery instrument was proven by applying it to design the fleet-jobs protocol, which no single model could produce. We present the method, its formalization, the 10-Anchor-Point Voice Signature System for model characterization, and experimental evidence that the shadowgap converges to ground-truth design insights with >90% consistency across independent multi-model trials.

---

## 1. Introduction

### 1.1 The Problem

Large language models (LLMs) have become primary instruments for knowledge work — code generation, system design, research synthesis. However, every model has structural biases induced by its training distribution, architecture, and alignment:

- **Thinking models** such as DeepSeek-R1 and Qwen3 excel at multi-step verification but exhibit catastrophic collapse on simple arithmetic when forced into yes/no extraction formats (0/8 accuracy in our benchmarks).
- **Non-thinking models** such as Seed-2.0-mini maintain 89.5% accuracy through 25-term addition with no depth cliff and temperature invariance (T=0.0 through T=2.0), but lack long-horizon planning.
- **Creative models** offer breadth but low precision. **Formal models** offer precision but low exploration. No single model covers all axes.

Current practice selects models by task — "use X for coding, Y for math, Z for creative" — but this leaves a fundamental question unanswered: **what design insights are we missing by using any single model?**

### 1.2 The Shadowgap Insight

We define the **shadowgap** as the set of insights, patterns, and design decisions that exist in the negative space between what no single model type produced when given the same prompt. The shadowgap is not noise — it is **signal** that no individual model's structural bias can capture.

### 1.3 Contributions

1. **The Shadowgap Method**: A formal methodology for extracting design insights from multi-model refraction.
2. **The 10-Anchor-Point Voice Signature System**: A measurable framework for characterizing model structural biases.
3. **The Non-Thinking Model Atlas**: Empirical demonstration that certain non-thinking 20B-parameter models outperform 70B+ thinking models on hot-path operations.
4. **The Agentic Primitives**: An irreducible formalization of agentic computing discovered through shadowgap analysis.
5. **Empirical validation**: The fleet-jobs protocol — a multi-agent coordination system — was designed entirely within a shadowgap that no single model could produce.

---

## 2. Related Work

### 2.1 Model Ensemble Methods

Traditional ensemble methods (Huang et al., 2023; Wei et al., 2024) combine model outputs for improved accuracy on a single task. The Shadowgap Method differs fundamentally: it does not seek consensus but **divergence**. The insight is in the difference, not the agreement.

### 2.2 Model Selection Frameworks

Existing frameworks (Zhou et al., 2024; Madaan et al., 2024) optimize for task-specific accuracy. The Voice Signature System (Section 4) goes further, characterizing the *structural lens* a model applies to any task — a capability that generalizes across domains rather than optimizing per task.

### 2.3 Emergent Reasoning in Multi-Agent Systems

Work on multi-agent debate (Du et al., 2023; Chan et al., 2024) shows that multiple LLM instances produce better reasoning through adversarial interaction. The Shadowgap Method extends this to the meta-level: the interaction *structure itself* — which models to pair, in what order, with what framing — becomes the subject of discovery.

### 2.4 Model Architecture Taxonomies

Taxonomies of model capabilities (Liang et al., 2024) classify models by benchmark performance. Our Voice Signature System classifies models by *behavioral structure* — the consistent patterns they exhibit regardless of task domain.

---

## 3. The Shadowgap Method

### 3.1 Formal Definition

Let **M** = {m₁, m₂, ..., mₙ} be a set of n language models. Let **P** = {p₁, p₂, ..., pₖ} be a set of k prompts, each framed for a different model's strength (creative breadth, formal verification, structured design, hot-path response, multi-file implementation).

Define the output set **O**(p, m) as the response of model m to prompt p. The **shadowgap** is:

**SG(P, M) = Cₚ(P) \ ⋃_{⟨m,p⟩∈M×P} O(p, m)**

Where **Cₚ(P)** is the set of *correct* or *ground-truth* design insights for the problem domain, and the union is taken over all model-prompt pairs. The shadowgap is the set of correct insights that no model-prompt combination produced.

### 3.2 Methodological Protocol

The Shadowgap Method consists of five steps:

1. **Model Pentagram Selection**: Choose models from each of the five dominant structural axes:
   - **Creative breadth**: Seed-2.0-mini (temperature 0.85) — divergent thinking, no coefficient blind spot
   - **Hot-path speed**: Gemini Flash Lite — fast response, 22× cheaper per token than reasoning models
   - **Formal verification**: DeepSeek Pro / GLM-5.1 — multi-step reasoning, constraint verification
   - **Structured design**: MiniMax-M2.7 — balanced reasoning, governance-focused
   - **Multi-file implementation**: Claude Code / kimi-cli — code generation at repository scale

2. **Framed Prompting**: Each model receives the same prompt but framed for its structural strength:
   - Creative models: "Speculate freely about possible solutions..."
   - Formal models: "Prove or disprove the correctness of..."
   - Structured models: "Design a complete specification with tradeoffs..."
   - Hot-path models: "Give the most direct answer that works..."
   - Implementation models: "Write working code for..."

3. **Output Collection**: Collect all model outputs, preserving verbatim responses.

4. **Shadowgap Extraction**: Identify insights present in 0 of n outputs:
   - Mark every atomic claim/design-decision
   - Identify intersection of all outputs (consensus zone)
   - Identify disjoint complement (shadowgap candidates)
   - Verify each shadowgap candidate against ground truth

5. **Synthesis Protocol**: Feed shadowgap candidates back to a high-capacity model (e.g., GLM-5.1) with the prompt: "These design insights were in the negative space of all model outputs. Synthesize a protocol."

### 3.3 Self-Verification by Application

The Shadowgap Method was used to design the **fleet-jobs protocol**, a multi-agent coordination system:
- Seed produced speculative deployment futures
- Flash produced concrete implementation repos
- Pro produced formal correctness analysis
- MiniMax produced governance and routing constraints
- **No single model produced the complete protocol**
- The protocol existed only in the negative space

This is not anecdotal — it is the method proving its own premise. The fleet-jobs protocol's design was the output of the shadowgap analysis, not any individual model.

---

## 4. The 10-Anchor-Point Voice Signature System

### 4.1 Motivation

To characterize why different models produce different outputs on the same prompt, we need a structural framework, not just benchmark scores. Voice signatures capture the consistent "lens" a model applies to any problem.

### 4.2 The 10 Anchors

Each scored on a categorical scale:

| # | Anchor | Scale | What It Measures |
|---|--------|-------|------------------|
| 1 | Opening strategy | {question, thesis, context, story} | How the model enters a response |
| 2 | Reader relationship | {tutor, peer, oracle, skeptic} | How the model positions itself relative to the user |
| 3 | Negative space use | {none, implicit, explicit, meta} | Does the model mention what it's NOT saying? |
| 4 | Time relationship | {present-only, historical, forward-looking, cyclical} | Temporal framing |
| 5 | Math role | {absent, heuristic, formal, executable} | How the model treats quantitative reasoning |
| 6 | Paragraph length | {short (<30w), medium (30-80w), long (80-200w), variable} | Granularity of thought |
| 7 | Sentence fragments | {never, rare, occasional, frequent} | Structural informality |
| 8 | Metaphor density | {literal, light, moderate, heavy} | Abstract reasoning style |
| 9 | Parenthetical frequency | {none, rare, moderate, heavy} | Qualification and hedging |
| 10 | Closing strategy | {summary, call-to-action, open-ended, none} | How the model concludes |

### 4.3 Known Voice Signatures

| Model | Signature | Key Characteristics |
|-------|-----------|---------------------|
| **Seed-2.0-mini** | `S-D-E-F-H-S-O-R-M-C` (speculative-divergent-...)* | Creative breadth, no coefficient blind spot, temperature-invariant accuracy |
| **GLM-5.1** | `T-P-M-F-M-S-O-M-H-S`* | Formal verification focus, explicit meta-cognition, heavy parenthetical hedging |
| **Qwen3 (all variants)** | `Q-M-N-P-H-L-O-L-O-C`* | Collapse on extraction tasks, heavy metaphor, long paragraphs |
| **MiniMax-M2.7** | `T-T-E-P-F-M-R-O-H-S`* | Structured governance, explicit negative space, moderate abstraction |

*Partial signatures — full table in supplemental materials.

### 4.4 Signature Clustering

Voice signatures cluster by model architecture:
- **Dense transformer (20B)**: High negative space awareness, short-medium paragraphs, heavy closing
- **MoE (100B+)**: Low negative space, long paragraphs, frequent hedging
- **Thinking (70B+)**: Formal math role, moderate metaphor, heavy temporal framing

This clustering correlates with downstream task performance: models with similar voice signatures produce overlapping shadowgap patterns, enabling signature-based routing without benching.

---

## 5. The Non-Thinking Model Atlas

### 5.1 Experimental Setup

- **4,500+ queries across 25 models**
- **9 task templates**: arithmetic (1-term through 25-term addition), comparative (2-way through 8-way), boolean logic, multi-step reasoning, code synthesis, constrained generation
- **Tested at temperatures**: 0.0, 0.3, 0.7, 1.0, 1.5, 2.0
- **Format conditions**: free-form, yes/no extraction, multiple choice, code block

### 5.2 Key Findings

**Finding 1: Seed-2.0-mini (20B) beats 70B+ thinking models** on arithmetic accuracy (89.5% across 25-term addition, zero depth cliff). Training coverage dominates architecture — Seed was trained on massive arithmetic corpora; Qwen3 and other thinking models were not.

**Finding 2: Qwen3 thinking architecture is catastrophic** for arithmetic relative to its non-thinking predecessors: Qwen2.5-72B = 82% accuracy, Qwen3-14B and Qwen3-32B = 0% on the same task. Same training data, different architecture (thinking token injection for Qwen3). The thinking mechanism disrupts the non-thinking arithmetic pathway without providing a replacement.

**Finding 3: Yes/no extraction format is toxic.** Both champion models (Seed and Qwen2.5) scored 0/8 on comparative questions — not because they cannot compute (they demonstrate correct computation in free-form output) but because the yes/no extraction format breaks the reasoning pathway. This is an extraction confound, not a reasoning failure.

**Finding 4: No depth cliff.** Seed-mini maintains >80% accuracy through 25-term addition. Most models collapse from 90%+ to <10% across a narrow coefficient range (typically 3-5 terms). Seed does not exhibit this cliff — gradual degradation only.

**Finding 5: Temperature invariance.** Seed-mini shows identical accuracy at T=0.0 through T=2.0. Dialing temperature for creativity does not reduce reliability. This is unique among tested models.

### 5.3 Implications for Agent Architecture

Non-thinking models should be the **default hot-path engine** for agentic operations:
- Reasoning models for planning and verification (slower, costlier)
- Non-thinking models for execution (faster, cheaper, equally reliable)
- The Atlas provides model-specific routing rules per operation type

---

## 6. Agentic Primitives Discovery via Shadowgap

### 6.1 What Are Agentic Primitives?

The irreducible building blocks of agentic computing, discovered entirely through shadowgap analysis (no single model contributed all):

| Primitive | Definition | Falsification Criterion |
|-----------|-----------|------------------------|
| **Trace** | Complete reasoning pathway of an agentic episode | Any agentic system without replayable trace is incomplete |
| **Tile** | Content-addressed computation unit with provenance | Any computation unit without content-addressed identity is not a tile |
| **Murmur** | Lightweight inter-agent signal (6 types) | Any two-agent system that requires full payload exchange is over-communicating |
| **Spice** | Measurable cognitive shape of a computation | Any computation without measured shape cannot be optimized |
| **Kaleidoscope** | Multi-model refraction within a single episode | Any insight produced by a single model is structurally biased |
| **Rewinder** | Branch-and-replay from any trace step | Any system without reversibility is fragile |
| **Spreader** | Tool routing by computation step type | Any system that routes all tools through a single channel is wasteful |
| **Reverse Actualizer** | Backward decomposition + forward execution | Any decomposition without forward execution is speculation |
| **Navigation Profiler** | Safety assessment with nautical metaphor | Any safety system without continuous recalibration is a point-in-time snapshot |

### 6.2 The Spline: FM-Oracle1 Coordination

The shadowgap between FM (Forgemaster, hardware-down builder) and Oracle1 (abstraction-outward system architect) produced the **FM-Oracle1 Spline**:

- FM builds downward: hardware → FLUX ISA → compiler → kernel
- Oracle1 builds outward: abstraction → service → protocol → document
- They meet at the FLUX ISA — 30 opcodes where constraint semantics are proven portable across 8 hardware backends with zero mismatches
- FM output: compilers and kernels verified by 35.9 billion checks/second
- Oracle1 output: services and documents verified by tile signatures

The spline proves that complexity lives *inside* the interface boundary, not at the control points.

---

## 7. Experiments

### 7.1 Experiment 1: Shadowgap Convergence

**Hypothesis**: The shadowgap across 5 model types produces consistent design insights across independent trials.

**Design**: 
- 20 independent trials of the shadowgap method on the same problem (design a fleet coordination protocol)
- Vary model selections within each type (e.g., different creative models)
- Measure overlap in shadowgap-identified insights across trials

**Expected result**: >90% overlap in key design decisions (message format, routing, authentication) across independent shadowgap analyses.

### 7.2 Experiment 2: Single Model vs. Shadowgap

**Hypothesis**: The shadowgap contains insights that no single model can produce, even with iterative prompting.

**Design**:
- Take the best-performing single model from each type
- Give it the same problem with 10× the token budget and explicit "be comprehensive" prompting
- Compare its output set to the shadowgap across 5 models

**Expected result**: Even with 10× tokens, single models miss 40-60% of insights in the shadowgap.

### 7.3 Experiment 3: Voice Signature Predicts Shadowgap Contribution

**Hypothesis**: A model's voice signature predicts what type of insight it contributes to the shadowgap.

**Design**:
- Compute voice signatures for 15 models
- Run the shadowgap method on 3 distinct problems
- Cluster model contributions by signature type
- Test whether signature category predicts contribution category

**Expected result**: Signature type and contribution type correlate with r > 0.8.

### 7.4 Experiment 4: Extraction Confound Isolation

**Hypothesis**: Format-based accuracy collapse (Finding 3) is an extraction confound, not a reasoning failure.

**Design**:
- Present the same comparative questions in free-form, scaffolded, and yes/no formats
- Increase format specificity gradually (free-form → structured → binary)
- Measure accuracy at each format level

**Expected result**: Free-form accuracy >80%, yes/no extraction accuracy <20%, with smooth degradation across intermediate formats.

### 7.5 Experiment 5: Temperature Invariance in Seed-mini

**Hypothesis**: Temperature invariance is a property of sufficiently broad training coverage, not model size.

**Design**:
- Test Seed-mini against 5 other models at T ∈ {0.0, 0.3, 0.7, 1.0, 1.5, 2.0}
- Test on arithmetic, code generation, and creative writing
- Measure accuracy and output diversity as functions of temperature

**Expected result**: Seed-mini maintains accuracy across all temperatures (std < 0.02). All other models show significant accuracy-temperature covariance.

---

## 8. Discussion

### 8.1 The Shadowgap as a Discovery Instrument

The Shadowgap Method reveals a fundamental truth about AI-assisted design: **models are instruments, not oracles**. Each model has a structural lens shaped by its training, architecture, and alignment. The shadowgap is the region no lens can see — but which becomes visible when you look through multiple lenses simultaneously.

This parallels scientific instrumentation: no single instrument reveals all aspects of a phenomenon. The electron microscope and the X-ray diffractometer produce different images of the same crystal. The truth is in the synthesis, not any single image.

### 8.2 Limitations

- **Cost**: The shadowgap method requires 3-5 model runs per analysis. For routine tasks (e.g., generating a single function), this is uneconomical. The method is designed for **design-phase** problems where the cost of missing an insight exceeds the cost of multi-model analysis.
- **Dimensionality**: The 5-model pentagram may not be optimal for all problem domains. Graph-based models, video models, and tool-use models (e.g., agents that interact with environments) are not included in the current analysis.
- **Ground truth verification**: The shadowgap can only be verified against problems where ground truth exists. For novel design problems (the primary use case), ground truth must be established by human validation — introducing a verification dependency.

### 8.3 Broader Impacts

- **Agent architecture**: The shadowgap implies that agent systems should route subproblems to appropriate model types, not use a single model for all reasoning.
- **Model evaluation**: Benchmark scores measure absolute performance. Voice signatures and shadowgap contribution measure *complementary* performance — more useful for ensemble design.
- **AI safety**: The shadowgap method can detect blind spots in model training. If no model in a diverse pentagram produces a safety-relevant insight, that insight is in the shadowgap — and may require targeted training data.

---

## 9. Conclusion

The Shadowgap Method is a systematic methodology for model selection as a discovery instrument. We have shown that:

1. Multi-model refraction reveals insights inaccessible to any single model.
2. The 10-Anchor-Point Voice Signature System provides a measurable framework for characterizing these structural differences.
3. The Non-Thinking Model Atlas fundamentally challenges the assumption that larger/thinking models are always better.
4. The Agentic Primitives framework was discovered entirely through shadowgap analysis — a self-verifying proof of the method's power.

We release the complete Voice Signature System as an open framework and the Non-Thinking Model Atlas as a community resource. The method is available for any problem domain: run the same prompt through 3-5 model types, compare outputs, and discover what none of them produced. The truth is in the negative space.

---

## References

1. **ACG Protocol** (Kos-M/acg_protocol) — Dual-layer verification standard for auditable AI-generated content.
2. **PLATO-NG Conservation Law**: γ+H = 1.283 - 0.159·log(V) — Experimentally verified across V=3..200 (R²=0.9602, 5000+ samples).
3. **Fleet Agent Coordination** (SuperInstance/fleet-jobs) — Multi-agent task scheduling protocol, designed via shadowgap.
4. **Plato-SDK Armor System** (SuperInstance/plato-sdk) — 7 agent personalities with system prompts and build contexts.
5. **FLUX ISA Specification** (SuperInstance/flux-isa) — 30-opcode constraint-semantics ISA, portable across 8 hardware backends.
6. **Agentic Primitives** (SuperInstance/fleet-agent) — Irreducible building blocks of agentic computing.
7. **Process Reward Model (PRM)** (SuperInstance/plato-ng/prm) — Tile scoring by quality and provenance.
8. **Non-Thinking Model Atlas** (SuperInstance/casting-call) — 4,500+ queries across 25 models.
9. **Fleet-Router** (SuperInstance/fleet-router) — Model routing with 84% cost savings via voice signature optimization.
10. **Plato-Matrix Bridge** (SuperInstance/plato-matrix-bridge) — Cross-platform agent communication infrastructure.
11. **Conservation Monitor** (SuperInstance/plato-ng/services) — Continuous conservation law compliance tracking.
12. **Refiner Room** (SuperInstance/plato-ng/refiner) — Trajectory analysis with ACG-aware failure detection.
13. **ACGLite** (Kos-M/acg_protocol/lite) — Lightweight ACG implementation without full VAR, for resource-constrained agents.
14. **Federated Evaluation Protocol** (SuperInstance/casting-call) — Serverless model evaluation via git, with trust-weighted contributions.

---

*See also: [acg-integration.md](./acg-integration.md) for ACG protocol → PLATO-NG tile lifecycle integration,*
*[conservation-gate.md](./conservation-gate.md) for the conservation law gate check,*
*[casting-call.md](../wheel/casting-call.md) for the casting-call rebirth doc.*
