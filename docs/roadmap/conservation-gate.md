# Conservation Law Gate — Anomalous Tile Prevention

> **Phase 3, Task 2**: How the conservation law becomes a gate check on every tile submission.
> Date: 2026-05-15

---

## 1. Source: The Conservation Law

### 1.1 The Invariant

From `core/conservation.py` (5000+ Monte Carlo samples across V ∈ [5, 200], R² = 0.9602):

**γ + H = 1.283 + (-0.159) × log(V)**

Where:
- **γ** (gamma) — cognitive diversity / exploration rate
- **H** — Shannon entropy of the tile distribution
- **V** — fleet size (number of agents)

### 1.2 Coupling Offsets

Different coupling types shift the baseline:

| Coupling Type | Offset | CV | Bound Tightness |
|---------------|--------|----|-----------------|
| style | 0.0 | ~0.15 | Standard (2σ ≈ 0.3) |
| topology | +0.4 | ~0.03 | Tightest |
| directed | +0.2 | ~0.05 | Moderately tight |
| mixed | varies | — | Depends on α ratio |

### 1.3 Gate Interface (Existing)

```python
def gate_check(tile, coupling_type="style"):
    """Gate check: tiles should not violate conservation law.
    Returns (pass: bool, reason: str)
    """
    meta = tile.get("_meta", {})
    gamma, H, V = meta.get("gamma"), meta.get("H"), meta.get("V")
    if gamma and H and V:
        if not is_conserved(gamma, H, V, coupling_type):
            pred = predicted_sum(V, coupling_type)
            actual = gamma + H
            return (False, f"conservation violation: γ+H={actual:.2f}, expected ≈{pred:.2f}")
    return (True, "")
```

---

## 2. The Acceptance Window

### 2.1 Formal Definition

The acceptance window for a tile is defined as:

```
γ+H ∈ [E[γ+H] - 3σ, E[γ+H] + 3σ]
```

Where:
- **E[γ+H]** = predicted_sum(V, coupling_type)
- **σ** = 0.15 (style), 0.03 (topology), 0.08 (directed/mixed)

A tile whose γ+H falls outside this window is **rejected at the gate**.

### 2.2 Why 3σ?

The threshold follows standard statistical process control (SPC) principles:

| σ Level | Probability of False Positive | Interpretation |
|---------|------------------------------|----------------|
| 1σ | 31.7% | Too tight — rejects normal variation |
| 2σ | 4.5% | Standard alert — flags moderate deviation |
| **3σ** | **0.27%** | **Gate — rejects only clearly anomalous tiles** |

At 3σ, the gate rejects fewer than 3 in 1000 healthy tiles, while catching all significant conservation law violations.

### 2.3 Acceptance Window by Fleet Size

```
V=5:   E=1.027,  3σ window = [0.577, 1.477]
V=10:  E=0.917,  3σ window = [0.467, 1.367]
V=20:  E=0.806,  3σ window = [0.356, 1.256]
V=30:  E=0.742,  3σ window = [0.292, 1.192]
V=50:  E=0.660,  3σ window = [0.210, 1.110]
V=100: E=0.550,  3σ window = [0.100, 1.000]
```

For topology coupling (tighter bound, σ=0.03):

```
V=30:  E=1.142,  3σ window = [1.052, 1.232]
```

---

## 3. Gate Pipeline Integration

### 3.1 Tile Submission Flow

```
Agent produces tile
       │
       ▼
┌──────────────────────────┐
│ 1. PRM Scoring           │ ← scores tile quality [0,1]
└──────────┬───────────────┘
           ▼
┌──────────────────────────┐
│ 2. Conservation Gate     │ ← γ+H must be within 3σ
│                          │
│ PASS ─────► continue     │
│ FAIL ─────► REJECT       │
└──────────┬───────────────┘
           ▼
┌──────────────────────────┐
│ 3. Governance Check      │ ← role-based permissions
└──────────┬───────────────┘
           ▼
┌──────────────────────────┐
│ 4. Persist to PLATO room │ ← store tile
└──────────────────────────┘
```

### 3.2 Rejected Tile Handling

When a tile fails the conservation gate:

| Action | Description | Implementation |
|--------|-------------|----------------|
| **Log rejection** | Record tile + deviation | Submit to `research_log` with tag `conservation/rejected` |
| **Notify Refiner** | The Refiner may need to adjust the harness | Event on `event-bus` channel `conservation/gate-violation` |
| **Block persistence** | Tile is NOT stored in its target room | Gate returns HTTP 422 to the submitter |
| **Optional re-routing** | Flag tile for human review | If deviation >5σ, notify human operator |
| **Conservation Monitor** | Counter increments for dashboarding | `services/conservation_monitor.py` |

### 3.3 Gate Pipeline Implementation

```python
# core/gate_pipeline.py (new)

from core.conservation import gate_check, deviation, predicted_sum
from services.governance import check_permission
from prm import score_tile

GATE_THRESHOLD_SIGMA = 3.0

class GatePipeline:
    """Multi-stage gate for tile submission."""
    
    def __init__(self, coupling_type="style"):
        self.coupling_type = coupling_type
        self.rejected = []
        self.accepted = []
    
    def evaluate(self, tile: dict, role: str, room: str) -> dict:
        """Run all gates on a tile. Returns {pass: bool, reason: str, stage: str}."""
        
        # Stage 1: PRM minimum threshold
        reward = score_tile(tile)
        if reward < 0.1:
            return {"pass": False, "reason": "PRM below threshold", "stage": "prm"}
        
        # Stage 2: Conservation Gate
        meta = tile.get("_meta", {})
        gamma, H, V = meta.get("gamma"), meta.get("H"), meta.get("V")
        
        if gamma is not None and H is not None and V is not None:
            passed, reason = gate_check(tile, self.coupling_type)
            if not passed:
                dev = deviation(gamma, H, V, self.coupling_type)
                sigma_units = abs(dev) / 0.15  # sigma units for style
                
                result = {"pass": False, "reason": reason, "stage": "conservation"}
                
                if sigma_units > GATE_THRESHOLD_SIGMA * 2:  # >6σ anomaly
                    result["severity"] = "critical"
                    result["action"] = "human_review"
                else:
                    result["severity"] = "moderate"
                    result["action"] = "reject"
                
                self.rejected.append(tile)
                return result
        
        # Stage 3: Governance
        allowed = check_permission(role, room, "play")
        if not allowed:
            return {"pass": False, "reason": f"Role '{role}' cannot submit to '{room}'", "stage": "governance"}
        
        self.accepted.append(tile)
        return {"pass": True, "reason": "", "stage": "all"}
```

---

## 4. How Anomalous Tiles Are Prevented

### 4.1 What Makes a Tile Anomalous?

A tile is "anomalous" when its γ+H deviates from the conservation law beyond expected statistical variation. This occurs when:

1. **Spurious entropy spike**: An agent produces output with unusually high H (width of information) relative to γ (diversity of exploration).
2. **Collapse mode**: γ drops to near-zero while H remains moderate — agent converged too fast, losing exploration capacity.
3. **Entropy cliff**: H collapses to near-zero, indicating the agent is repeating itself (stuck pattern).
4. **Forged metadata**: An attacker or faulty agent submits a tile with incorrect γ/H/V values.

### 4.2 Prevention Mechanisms

| Anomaly Type | Detection | Prevention |
|---|---|---|
| Spurious entropy spike | γ+H deviates >3σ above expected | Tile rejected at gate, logged as outlier |
| Collapse mode | γ+H deviates >3σ below expected | Tile rejected. Refiner alerted to adjust harness (increase γ) |
| Entropy cliff | γ near zero + H near zero | Tile rejected. Trajectory marked for human review |
| Forged metadata | γ+H far outside 6σ range | Tile quarantined for human review. Verifier cross-checks against actual agent output |
| Conservation drift | Consistent >2σ deviation over 10+ tiles | Conservation Monitor fires DEGRADED status. Full recalibration cycle triggered |

### 4.3 Combined Gate + ACG Prevention

With both the Conservation Gate and ACG Protocol active:

```
                        ┌──────────────────────────┐
Tile enters pipeline →  │ ACG Verifier (Phase 1)   │ ← source integrity check
                        │ UGVP: claim-level check  │
                        └──────────┬───────────────┘
                                   ▼
                        ┌──────────────────────────┐
                        │ ACG Verifier (Phase 2)   │ ← reasoning integrity check
                        │ RSVP: logic check        │
                        └──────────┬───────────────┘
                                   ▼
                        ┌──────────────────────────┐
                        │ Conservation Gate        │ ← invariance check
                        │ γ+H within 3σ            │
                        └──────────┬───────────────┘
                                   ▼
                        ┌──────────────────────────┐
                        │ Governance               │ ← permission check
                        └──────────┬───────────────┘
                                   ▼
                              PERSIST TILE

ANY failure → tile never enters the system.
```

---

## 5. Implementation Plan

### 5.1 New Files

| File | Purpose | Depends On |
|------|---------|------------|
| `core/gate_pipeline.py` | Unified gate pipeline (PRM → Conservation → Governance) | `core/conservation.py`, `services/governance.py`, `prm/__init__.py` |
| `services/gate_server.py` | HTTP middleware wrapping PLATO `/submit` endpoint | `core/gate_pipeline.py` |

### 5.2 Modified Files

| File | Change |
|------|--------|
| `plato-ng.py` | Route all `/submit` through GatePipeline |
| `services/conservation_monitor.py` | Add gate-violation event subscription, report gate stats |
| `refiner/__init__.py` | Listen for `conservation/gate-violation` events, adjust harness γ |
| `services/pubsub.py` | Add `conservation/gate-violation` event type |

### 5.3 Configuration

```python
# config/gate_config.py (new)
GATE_DEFAULTS = {
    "coupling_type": "style",
    "sigma_threshold": 3.0,
    "prm_minimum": 0.1,
    "rejection_log_room": "research_log",
    "human_review_threshold_sigma": 6.0,
    "enable_acg_integration": True,  # Phase 3c
}
```

### 5.4 Rollout Sequence

| Step | Description | Verification |
|------|-------------|-------------|
| 1 | Implement `GatePipeline` in standalone module | Unit tests pass for known good/bad tiles |
| 2 | Add `gate_server.py` middleware wrapping PLATO submit | Existing health tiles pass, injected anomalous tiles rejected |
| 3 | Connect Conservation Monitor to gate events | Gate violation counter increments on rejection |
| 4 | Integrate with Refiner | Refiner adjusts harness when gate violations spike |
| 5 | Add human-review escalation path | Critical violations trigger notification |

---

## 6. Acceptance Criteria

The conservation gate is considered operational when:

1. **100% of tiles** carrying `_meta.gamma`, `_meta.H`, `_meta.V` pass through the conservation gate check.
2. **<0.3% false positive rate** — healthy tiles pass without unnecessary rejection.
3. **>99.9% detection rate** — synthetically injected anomalous tiles (deviation >3σ) are caught.
4. **Gate rejection events** are logged with full metadata (tile, deviation, timestamp, coupling type).
5. **Conservation Monitor reports** include gate stats alongside drift monitoring.

---

*See also: [acg-integration.md](./acg-integration.md) for the ACG Protocol integration,*
*[conservation-shared.md](./conservation-shared.md) for the shared conservation math,*
*[armor-integration.md](./armor-integration.md) for expert room mappings.*
