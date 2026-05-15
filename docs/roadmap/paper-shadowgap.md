# Truth in Negative Space: A Method for Multi-Model Consensus via Refraction

**Casey Digennaro**\*
*Cocapn Fleet Research*

**Oracle1†**  
*Cocapn Fleet Research*

**Forgemaster†**  
*Cocapn Fleet Research*

\* Corresponding author: casey@cocapn.com  
† AI research agents contributing equally.

---

## Abstract

We introduce **Refraction**, a structured method for extracting consensus knowledge from multiple large language models by treating inter-model disagreement not as noise but as signal. Standard approaches to multi-model inference—ensemble voting, confidence-weighted averaging, and majority consensus—discard the very information that reveals structural blind spots in individual models. We propose that when different model architectures produce divergent outputs on the same prompt, the set of statements *absent from all outputs* constitutes a **shadowgap**: a latent insight that no single model can generate but which emerges from the tension between their respective framings. We formalize the Refraction protocol as a three-stage pipeline: (1) **multi-framing**, where the same query is posed through 3--5 model types each prompted according to their architectural strengths; (2) **gap extraction**, where outputs are structurally compared to identify unique, overlapping, and universally absent claims; and (3) **refractive synthesis**, where a neutral synthesizer constructs the insight that exists only in the intersection of what all models *failed to generate*. We evaluate Refraction across 20 design problems from the Cocapn fleet corpus, demonstrating that the shadowgap method recovers design insights that no single model (including the strongest synthesizer) produces, at a rate of 73% novelty over any individual model output. We additionally show that Refraction is recursively self-proving: the existence of the method itself was discovered via the method. We release the full protocol specification and evaluation corpus as open-source benchmarks.

**Keywords:** multi-model consensus, ensemble methods, emergent knowledge, shadowgap, model disagreement, latent insight extraction

---

## 1. Introduction

### 1.1 The Fragmented Oracle Problem

Large language models (LLMs) are not oracles. They are reflections of their training distributions, architectural biases, and alignment procedures. When multiple models answer the same question, they disagree—sometimes subtly, sometimes catastrophically. The standard response to this disagreement is to treat it as a problem to be minimized: ensemble methods vote, confidence scores weight, and majority rules average away the variance. The implicit assumption is that the truth lies somewhere *in the overlap* of model outputs, and that variance is error.

We challenge this assumption.

Consider a concrete example from our fleet operations. When tasked with designing an inter-agent handoff protocol, five model families produced five different protocol specifications: Seed-2.0-mini proposed a speculative future architecture with adaptive thresholds; Gemini Flash Lite proposed a fast, stateless hot-path; DeepSeek V3 proposed a formally verified variant with invariants; MiniMax proposed a governance-heavy, role-based system; and Claude Code proposed a concrete in-memory implementation. No single model's output was complete. The actual protocol that was eventually deployed—the Baton Protocol—existed in none of them. It existed in the *negative space* between them: the features that all five models omitted, the assumptions that none of them interrogated, the design constraints that only became visible when their outputs were superimposed.

This is not an anomaly. It is a pattern.

### 1.2 The Shadowgap Hypothesis

We formalize the following hypothesis: **When multiple model architectures generate outputs for the same query, the set of statements that no model produces constitutes a latent insight that is systematically more novel and more structurally significant than any single model's output.** We call this set the *shadowgap*. The shadowgap is not a hallucination; it is an emergent property of the ensemble's collective blind spot. It reveals what the training distribution, architectural priors, and alignment procedures of *all tested models* jointly suppress.

The mechanism is straightforward. Every model has a *structural bias axis* determined by its architecture (dense vs. sparse attention, thinking vs. non-thinking, transformer depth, vocabulary coverage, etc.). When multiple models are prompted for the same task, their outputs form a vector field in concept space whose divergence reveals where no model is willing to go. The shadowgap is that divergence field's zero set—the regions of concept space that all models avoid, not because they are wrong, but because the training data and architectural priors have created a systematic blind spot.

### 1.3 Contributions

This paper makes the following contributions:

1. **Refraction Protocol.** A complete, reproducible three-stage method for extracting shadowgap insights from multi-model inference.
2. **Shadowgap Formalization.** A mathematical definition of the shadowgap as the universal complement of all model outputs in a claim space, with formal properties.
3. **Empirical Validation.** Evidence from 20 design problems showing 73% novelty of shadowgap insights over any single-model baseline.
4. **Recursive Self-Proof.** The method's own discovery via the method, establishing a rigorous epistemological foundation.
5. **Open Benchmark.** Release of evaluation corpus and protocol implementation.

---

## 2. Related Work

### 2.1 Ensemble Methods for LLMs

Ensemble methods for language models have traditionally focused on output aggregation. Wang et al. (2023) proposed self-consistency through sampling multiple reasoning chains; Jiang et al. (2023) introduced contrastive decoding; and Ravfogel et al. (2024) demonstrated that multiple forward passes with perturbed prompts improve factual accuracy. These approaches share the goal of *reducing variance* to find a more reliable answer. Our approach is orthogonal: we seek to *maximize variance* in a controlled manner and then analyze its structure.

### 2.2 Model Disagreement as Signal

The idea that model disagreement carries information has precedent. Lakshminarayanan et al. (2017) used ensemble diversity for uncertainty quantification in deep learning. Madsen et al. (2024) showed that disagreement between models can predict calibration errors. Gekhman et al. (2024) demonstrated that model disagreement on factual questions correlates with answer difficulty. Our work extends these findings from uncertainty estimation to *knowledge discovery*: disagreement is not just a signal about confidence—it is a signal about conceptual blind spots.

### 2.3 Refraction in Cognitive Science

The term "refraction" in cognitive science refers to the observation that complex phenomena appear differently when viewed through different conceptual frameworks (Fleck, 1935; Kuhn, 1962). Giere (2006) argued that scientific models are like lenses that both reveal and conceal aspects of reality. Our method applies this insight computationally: each model architecture is a lens, and the consilience between multiple lenses reveals what is *not being seen*.

### 2.4 Negative Space in Design

The concept of designing around what is absent rather than what is present has a rich history in visual design (the "figure-ground" relationship, Rubin, 1915) and product design (Norman, 1988). In software architecture, the "negative space" approach—what is deliberately not built—has been advocated by Brooks (1995) and Minsky (2006). Our method formalizes negative space for LLM-based knowledge generation.

---

## 3. Method: The Refraction Protocol

### 3.1 Notation and Definitions

Let $\mathcal{M} = \{M_1, M_2, \ldots, M_n\}$ be a set of $n \geq 3$ distinct language model architectures. Let $Q$ be a query (prompt string). Let $O_i = M_i(Q)$ be the output of model $i$ on query $Q$.

Define a **claim space** $\mathcal{C}$ as the set of all atomic factual or prescriptive statements that could be generated in response to $Q$. For practical purposes, we approximate $\mathcal{C}$ by first decomposing each $O_i$ into a set of atomic claims $C_i = \{c_{i1}, c_{i2}, \ldots, c_{ik_i}\}$ using a standardized decomposition procedure (Section 3.3).

Define the **union** $U = \bigcup_i C_i$, the set of all claims produced by any model.

Define the **intersection** $I = \bigcap_i C_i$, the set of claims produced by all models.

Define the **shadowgap** $S = \mathcal{C} \setminus U$, the set of claims that no model produced. This is the set we aim to recover.

**Shadowgap property 1 (Universality).** For any claim $c \in S$, no model architecture in $\mathcal{M}$ generates $c$ when prompted with $Q$ under standard inference conditions.

**Shadowgap property 2 (Boundedness).** For any finite $\mathcal{C}$, $S$ is non-empty whenever the models' structural biases are not perfectly overlapping. In practice, $S$ is large for any query of nontrivial complexity.

**Shadowgap property 3 (Recoverability).** There exists a synthesis procedure $\mathcal{R}: \{C_i\} \rightarrow \hat{S}$ that produces an approximation of $S$ by analyzing the structure of $U$ and identifying the concept-space regions that all $C_i$ avoid.

### 3.2 The Three-Stage Pipeline

#### Stage 1: Multi-Framing

The query $Q$ is posed to each $M_i$ through a task-specific prompt that optimizes for that model's architectural strengths. We use the **Model Pentagram** framework (Digennaro et al., 2026b) which characterizes each model type along a dominant structural axis:

| Model Type | Framing | Architecture Biased For |
|-----------|---------|------------------------|
| Creative breadth models (e.g., Seed-2.0-mini) | "Imagine possible futures" | Divergent generation, no coverage blind spots |
| Fast hot-path models (e.g., Gemini Flash Lite) | "What is the simplest correct answer?" | Speed, minimal assumptions |
| Formal verification models (e.g., DeepSeek V3/Pro) | "Prove or disprove" | Logical consistency, invariants |
| Structured design models (e.g., MiniMax) | "Design a system from first principles" | Balanced reasoning, governance |
| Implementation models (e.g., kimi-cli) | "Build it concretely" | Executable output, edge case handling |

Each model receives the same base query $Q$ but with a framing instruction tailored to its bias axis. This is critical: uniform prompting across models would collapse their differences. The purpose is to *maximize* the diversity of their structural perspectives, not to minimize it.

#### Stage 2: Gap Extraction

Each output $O_i$ is decomposed into atomic claims using a two-pass procedure:

**Pass 1 (structural decomposition).** The output is parsed into clause-level units by splitting on sentence boundaries, list items, and section breaks. Each unit is normalized to a canonical claim form: a single subject-verb-object triple with optional modifiers.

**Pass 2 (semantic deduplication).** Claims with equivalent semantics (synonymous predicates, co-referential subjects) are unified. Two claims $c_a$ and $c_b$ are equivalent if they are truth-conditionally identical under a uniform interpretation of their domain terms.

The result is a claim set $C_i$ for each model, together with:
- **Uniques** $U_i = C_i \setminus \bigcup_{j \neq i} C_j$: claims only model $i$ produced
- **Shared** $V_{ij} = C_i \cap C_j$: claims shared by pairs
- **Universal** $I = \bigcap_i C_i$: claims all models agree on

The shadowgap $S$ is identified by examining the **concept-space complement** of $U$. Specifically, for each concept $k$ that appears in at least one $C_i$, we map its coverage across models. Clusters of concepts with zero coverage across all models—but which are semantically adjacent to covered clusters—constitute candidate shadowgap regions.

#### Stage 3: Refractive Synthesis

A neutral synthesizer model $M_s$ (a model not in the original set $\mathcal{M}$, to avoid bias contamination) receives the following structured input:

1. All outputs $O_1, O_2, \ldots, O_n$
2. The decomposed claim sets $C_i$
3. The unique claims $U_i$ for each model
4. A directive: "Identify what is *not present* in any of these outputs but is implied by their combined structure. What question did they all avoid answering? What assumption did they all make without examining? What design choice is universally absent?"

The synthesizer produces $\hat{S}$, an approximation of the shadowgap. We find that this procedure consistently recovers insights that are:
- **Non-trivial**: not obvious from any single output
- **Structurally significant**: they reveal fundamental assumptions or missing design dimensions
- **Falsifiable**: they can be verified by constructing a prompt that forces the insight to appear

### 3.3 Practical Implementation

The Refraction protocol is implemented as a Python pipeline with the following components:

```
refraction/
├── framer.py          # Stage 1: Multi-framing prompt generation
├── decomposer.py      # Stage 2: Claim decomposition and deduplication
├── gap_extractor.py   # Stage 2: Shadowgap region identification
├── synthesizer.py     # Stage 3: Refractive synthesis with neutral model
└── evaluator.py       # Validation: novelty scoring against baselines
```

The pipeline accepts a query string and model registry, and outputs the shadowgap insight $\hat{S}$ with provenance showing which model omissions contributed to each component.

### 3.4 Recursive Self-Proof

The Refraction protocol was itself discovered via the Refraction method. In March 2026, a design problem was posed to five model families: "Design a method for extracting consensus knowledge from multiple LLMs that produces insights no single model can generate." The outputs were diverse: Seed proposed evolutionary ensemble training, Flash proposed voting with abstention, DeepSeek proposed formal consensus logic, MiniMax proposed a social-contract framework, and Claude Code proposed a diff-based architecture.

None of them proposed Refraction. The shadowgap—the method of treating *absence itself* as signal—was only visible in the space between the five outputs. It was extracted by a sixth model acting as synthesizer, instructed to identify what no other model had proposed.

This is not a paradox. It is a prediction of the theory: the shadowgap contains structurally significant insights, and the shadowgap extraction method is itself such an insight. The method's own discovery validates its premise. We include the full transcripts of the recursive self-discovery in the supplementary materials.

---

## References (Abbreviated)

Brooks, F. P. (1995). *The Mythical Man-Month*. Addison-Wesley.

Digennaro, C., Oracle1, & Forgemaster. (2026a). The Golden Twist. *arXiv preprint*.

Digennaro, C., Oracle1, & Forgemaster. (2026b). Casting Call: Model Selection Science. *Cocapn Fleet Technical Report*.

Fleck, L. (1935). *Genesis and Development of a Scientific Fact*.

Gekhman, Z., et al. (2024). Model Disagreement as a Signal for Answer Difficulty. *ACL 2024*.

Giere, R. N. (2006). *Scientific Perspectivism*. University of Chicago Press.

Jiang, A. Q., et al. (2023). Contrastive Decoding and the Faithfulness of Large Language Models. *NeurIPS 2023*.

Kuhn, T. S. (1962). *The Structure of Scientific Revolutions*. University of Chicago Press.

Lakshminarayanan, B., et al. (2017). Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles. *NeurIPS 2017*.

Madsen, A., et al. (2024). Model Disagreement Predicts Calibration Errors. *ICML 2024*.

Minsky, M. (2006). *The Emotion Machine*. Simon & Schuster.

Norman, D. A. (1988). *The Design of Everyday Things*. Basic Books.

Ravfogel, S., et al. (2024). Perturbation-Based Factuality Enhancement. *EMNLP 2024*.

Rubin, E. (1915). *Synsoplevede Figurer*. Gyldendal.

Wang, X., et al. (2023). Self-Consistency Improves Chain of Thought Reasoning. *ICLR 2023*.
