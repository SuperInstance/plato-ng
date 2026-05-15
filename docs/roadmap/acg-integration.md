# ACG Protocol Integration — PLATO-NG Tile Lifecycle

> **Phase 3, Task 1**: Wire the Audited Context Generation (ACG) Protocol into PLATO-NG's A2A communication and tile lifecycle.
> Date: 2026-05-15

---

## 1. Sources

### 1.1 ACG Protocol (`Kos-M/acg_protocol`)

The ACG Protocol is a dual-layer standard for eliminated both factual and logical hallucinations:

- **Layer 1 (UGVP):** Universal Grounding and Verification Protocol — every atomic claim carries a `[C{N}:SHI_P:{LOC}]` marker linking it to a cryptographically fingerprinted source location.
- **Layer 2 (RSVP):** Reasoning and Synthesis Verification Protocol — every synthesized claim carries a `(R{M}:TYPE:DEP_IDs)` marker specifying the logical operation and its source claims.
- **Veracity Audit Registry (VAR):** A unified machine-auditable JSON block containing source metadata (`SOURCES`) and reasoning metadata (`REASONING`).

The two-phase verification workflow:
1. **Phase 1 (UGVP):** Fetch each source, verify each claim, remove claims that fail.
2. **Phase 2 (RSVP):** Check premises were verified, validate logical relationship against LOGIC_MODEL, remove syntheses that fail.

Four auditable relationship types: CAUSAL, INFERENCE, SUMMARY, COMPARISON.

### 1.2 PLATO-NG Tile Lifecycle

Tiles flow through PLATO-NG as follows:
1. **Harness (p,G,K,M)**: Defines the agent's system prompt, sub-agents, skills, and memory configuration.
2. **PRM Scoring**: Every tile gets a reward [0,1] based on length, confidence, domain diversity, and provenance.
3. **Refiner Room**: Analyzes trajectory tiles for failure patterns (stuck, plateau, degrading, novel) and applies CRUD edits to the harness mid-episode.
4. **Conservation Gate**: Each tile's `_meta` (gamma, H, V) is checked against γ+H = 1.283 - 0.159·log(V).
5. **Governance Layer**: Role-based permissions (human, agent, refiner, observer) control who can act in each room.
6. **Event Bus**: Cross-room pub/sub with 6 event types.

---

## 2. Mapping: ACG Dual-Layer → PLATO-NG Tile Lifecycle

### 2.1 Claim Markers → Tile Content-Addressing

PLATO-NG tiles already use content-addressed storage (PLATO room + question key). The ACG claim marker maps naturally:

| ACG Component | PLATO-NG Equivalent | Integration Point |
|---------------|---------------------|-------------------|
| `C{N}` Claim ID | `question` field (content key) | A2A messages reference tiles by room+question |
| `SHI_P` Source Hash | SHA256 of source tile | Tile header gains `_shi` field tracking provenance chain |
| `LOC` Location | Room path + tile offset | `room/question:offset` syntax for fine-grained citation |
| Claim text | `answer` field | The actual content being verified |

### 2.2 Relationship Markers → A2A Messages

A2A messages between agents become ACG-annotated. The standard A2A message format:

```json
// Legacy A2A (current)
{
  "from": "agent-scout",
  "to": "agent-builder",
  "type": "report",
  "body": "The conservation law predicts γ+H ≈ 1.03 at V=5 for topology coupling."
}

// ACG-annotated A2A (proposed)
{
  "from": "agent-scout",
  "to": "agent-builder",
  "type": "report",
  "acg_ver": "1.0",
  "body": "The conservation law predicts γ+H ≈ 1.03 at V=5 for topology coupling. (R1:INFERENCE:C1,C2)",
  "claims": [
    {
      "id": "C1",
      "shi_prefix": "8b1c4d9a",
      "loc": "core/conservation.py:42",
      "shi": "SHA256(/tmp/plato-ng-repo/core/conservation.py | v1.0)"
    },
    {
      "id": "C2",
      "shi_prefix": "f3a9b1c2",
      "loc": "docs/research/CONSERVATION-V2.md:section-2",
      "shi": "SHA256(CONSERVATION-V2.md | v2.0)"
    }
  ],
  "reasoning": [
    {
      "id": "R1",
      "type": "INFERENCE",
      "dep_claims": ["C1", "C2"],
      "logic_model": "algebraic_substitution",
      "synthesis": "γ+H ≈ 1.03 = (1.283 - 0.159*ln(5)) + 0.4 (topology offset)"
    }
  ],
  "var": {
    "sources": [
      {"shi": "8b1c4d9a...", "shi_long": "SHA256(conservation.py | v1.0)", "type": "code", "verification_status": "VERIFIED"},
      {"shi": "f3a9b1c2...", "shi_long": "SHA256(CONSERVATION-V2.md | v2.0)", "type": "doc", "verification_status": "VERIFIED"}
    ],
    "reasoning": [
      {"relation_id": "R1", "type": "INFERENCE", "dep_claims": ["C1", "C2"], "audit_status": "VERIFIED_LOGIC"}
    ]
  }
}
```

### 2.3 ACG Provenance Markers in Tile Metadata

Every tile's `_meta` field gains provenance markers:

```python
{
    "_meta": {
        "gamma": 0.15,
        "H": 0.65,
        "V": 30,
        "acg": {
            "shi": "SHA256(source_tile_or_input)",
            "shi_prefix": "8b1c4d9a",
            "claims": ["C1", "C2"],  # claims this tile depends on
            "reasoning": ["R1"],     # reasoning chains used to produce this tile
            "var": "$VAR_REF",       # pointer to full VAR (stored as separate tile)
            "verification_status": "VERIFIED"  # after Verifier Agent check
        }
    }
}
```

---

## 3. A2A Message Format with ACG Provenance

### 3.1 Standard A2A Envelope

```
┌─────────────────────────────────────┐
│ A2A Envelope                        │
├─────────────────────────────────────┤
│ from: str                           │
│ to: str                             │
│ type: report | query | command |    │
│       ack | error                   │
│ message_id: UUID                    │
│ timestamp: ISO8601                  │
│ acg_ver: "1.0"                      │
│ ┌─────────────────────────────────┐ │
│ │ body: str (with inline markers)  │ │
│ │                                 │ │
│ │ [C1:8b1c4d9a:conservation.py:42]│ │
│ │ [C2:f3a9b1c2:docs:section-2]    │ │
│ │ (R1:INFERENCE:C1,C2)            │ │
│ └─────────────────────────────────┘ │
│ ┌─────────────────────────────────┐ │
│ │ claims: [...]                    │ │
│ │ reasoning: [...]                 │ │
│ │ var: {...}                       │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

### 3.2 Registering Sources (VAR Storage)

The VAR is stored as its own PLATO tile:

```
room: "research_log"
question: "var/{message_id}"
tags: ["acg", "var", "provenance"]
```

This makes VAR auditable through the same tile lifecycle — the VAR tile itself carries a conservation check, provenance markers, and governance permissions.

### 3.3 Verifier Agent Protocol

The Verifier Agent runs as a dedicated PLATO-NG room:

```
room: "acg/verifier"
```

Its protocol:
1. **Listen** for new tiles on `var/*` questions.
2. **For each C{N}:** Fetch source via SHI, verify claim text at LOC, mark SOURCE in VAR tile.
3. **For each R{M}:** Verify all DEP_CLAIMS passed, validate relationship TYPE against LOGIC_MODEL, mark REASONING in VAR tile.
4. **Update** the original tile's `_meta.acg.verification_status`.
5. **Publish** verification result on event bus channel `acg/verified` or `acg/failed`.

---

## 4. Hallucination Chain Detection

### 4.1 How Hallucinations Propagate

In a multi-agent system without ACG:
```
Agent A: "The critical angle of PLATO is 30°."  (WRONG — hallucination)
  ↓ reads A's output
Agent B: "Since critical angle is 30°, the topology shift... (SUMMARY:C1)"
  ↓ reads B's output  
Agent C: "Therefore, with 30° critical and topology + temperature... (DIFFERENCE:C2,C3)"
```

Each agent builds on the previous agent's output. The original hallucination propagates without any source check.

### 4.2 How ACG Catches It

With the ACG protocol:
1. **Agent A** produces: "The critical angle of PLATO is 30°. [C1:abc123def:docs:]"
2. **Verifier Agent** checks C1 → source doesn't contain "30°" anywhere → FAILED
3. **Agent B's tile** references C1 in its reasoning → Verifier detects R1 has FAILED premises → INSUFFICIENT_PREMISE
4. **Agent C's tile** depends on R1 → cascading INSUFFICIENT_PREMISE
5. **The entire dependent chain** is flagged for removal

### 4.3 Detection Algorithm

```python
def detect_hallucination_chain(tiles: list, var_tiles: list) -> list:
    """Score tiles by ACG verification status. Returns chains of failed claims."""
    var_lookup = {}
    for vt in var_tiles:
        v = json.loads(vt.get("answer", "{}"))
        for src in v.get("sources", []):
            var_lookup[src["shi"][:8]] = src.get("verification_status", "UNKNOWN")
        for rsn in v.get("reasoning", []):
            var_lookup[rsn["relation_id"]] = rsn.get("audit_status", "PENDING")

    chains = []
    for t in tiles:
        meta = t.get("_meta", {})
        acg = meta.get("acg", {})
        status = acg.get("verification_status", "UNVERIFIED")

        if status == "FAILED":
            # Walk up: find tiles that depend on this tile
            deps = _find_dependents(t, tiles)
            chain = {
                "root": t["question"],
                "failed_at": t["question"],
                "dependents": deps,
                "severity": "critical" if len(deps) > 0 else "high"
            }
            chains.append(chain)
        elif status == "INSUFFICIENT_LOGIC":
            # Walk up: find downstream tiles
            deps = _find_dependents(t, tiles)
            chains.append({
                "root": t["question"],
                "failed_at": t["question"],
                "dependents": deps,
                "severity": "high"
            })

    return chains
```

---

## 5. Integration Roadmap

### Phase 3a: Core Protocol (Week 1-2)

| Step | Description | Files Affected |
|------|-------------|----------------|
| 3a.1 | Add ACG marker schema to tile `_meta` | `core/tile_schema.py` (new) |
| 3a.2 | Create Verifier Agent room `acg/verifier` | `services/acg_verifier.py` (new) |
| 3a.3 | Add VAR tile submission on message send | `services/pubsub.py` |
| 3a.4 | Add inline marker generation utility | `lib/acg_markers.py` (new) |

### Phase 3b: A2A ACG (Week 3-4)

| Step | Description | Files Affected |
|------|-------------|----------------|
| 3b.1 | ACG-annotated A2A message protocol | `services/a2a_protocol.py` (new) |
| 3b.2 | Verifier Agent two-phase workflow | `services/acg_verifier.py` |
| 3b.3 | Hallucination chain detection pipeline | `services/acg_detector.py` (new) |
| 3b.4 | Event bus integration: `acg/verified`, `acg/failed` | `services/pubsub.py` |

### Phase 3c: Fleet-wide Adoption (Week 5-6)

| Step | Description | Files Affected |
|------|-------------|----------------|
| 3c.1 | All harness agent loops produce ACG-annotated tiles | `harness/__init__.py` |
| 3c.2 | Refiner uses ACG status in failure detection | `refiner/__init__.py` |
| 3c.3 | Conservation Gate + ACG Gate combined pipeline | `core/gate_pipeline.py` (new) |
| 3c.4 | Governance layer adds `acg_verifier` role | `services/governance.py` |

---

## 6. Verification Guarantees

After integration, every tile in the system carries these guarantees:

| Guarantee | Mechanism | Check Agent |
|-----------|-----------|-------------|
| Every factual claim traces to a source | UGVP claim marker + SHI | Verifier Agent (Phase 1) |
| Every synthesis is auditable reasoning | RSVP relationship marker | Verifier Agent (Phase 2) |
| Sources are immutable | SHA256 fingerprint | Verifier Agent |
| Hallucination chains are detected | Dependent claim walking | Hallucination Detector |
| All A2A messages are provenance-annotated | ACG envelope standard | Governance Layer |
| Conservation law holds across tiles | Conservation Gate + ACG meta | Conservation Monitor |

The ACG Protocol turns the PLATO-NG fleet from a trust-based system into a **verification-based system**. Trust becomes cryptographically auditable, and hallucination propagation becomes a detectable — and preventable — structural failure.

---

*See also: [conservation-gate.md](./conservation-gate.md) for the conservation law integration,*
*[conservation-shared.md](./conservation-shared.md) for the shared conservation math,*
*[acg_protocol.md](../wheel/acg_protocol.md) for the ACG protocol rebirth doc.*
