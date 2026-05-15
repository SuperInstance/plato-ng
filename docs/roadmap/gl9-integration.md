# GL(9) Integration Plan

> **Phase 1, Task 3**: Apply the GL(9) breakthrough from holonomy-consensus to PLATO-NG.
> Date: 2026-05-15

---

## 1. The Problem: SO(3) Correlation Destruction

In the original holonomy-consensus implementation (`/tmp/holonomy-consensus/src/consensus.rs`), holonomy was measured using **3×3 SO(3) rotation matrices**:

```rust
pub struct HolonomyMatrix(pub [[f64; 3]; 3]);
```

**Deep-dive experiments showed that 3D projection DESTROYS correlation** between holonomy and alignment:

```
3D SO(3): r = -0.045  (essentially zero — all correlation destroyed)
```

Why? Agent intent operates across **9 dimensions** (CI facets C1-C9). Projecting down to 3D loses 6 dimensions of information. Two completely different intent vectors can project to the same 3D vector:

| Intent Vector A | Intent Vector B | Projected to 3D |
|-----------------|-----------------|-----------------|
| [1, 0, 0, 0.5, 0, 0, 0, 0, 0] | [1, 0, 0, 0, 0, 0, 0, 0, 0.5] | Both become [1, 0, 0] |

**Identical in 3D. Different in 9D.** The 3D model literally cannot distinguish them.

---

## 2. The Fix: GL(9) General Linear Group

The breakthrough (`/tmp/holonomy-consensus/src/zhc_gl9.rs`) replaces 3×3 rotation matrices with **9×9 general linear matrices** operating on 9D intent vectors.

### 2.1 The 9 CI Facets

| Index | Facet | Description |
|-------|-------|-------------|
| 0 | C1 Boundary | System boundaries and scope |
| 1 | C2 Pattern | Recognized patterns |
| 2 | C3 Process | Process models |
| 3 | C4 Knowledge | Knowledge structures |
| 4 | C5 Social | Social dynamics |
| 5 | C6 Deep Structure | Underlying structures |
| 6 | C7 Instrument | Instruments and tools |
| 7 | C8 Paradigm | Paradigmatic frameworks |
| 8 | C9 Stakes | Stakes and values |

### 2.2 Mathematics

For a cycle γ of agents exchanging intent transforms:

```
Hol(γ) = Πᵢ Tᵢ    (product of 9×9 GL(9) matrices around the cycle)
```

- **||Hol(γ) − I||_F < ε** → Consistent (zero holonomy)
- **||Hol(γ) − I||_F ≥ ε** → Inconsistent, locate fault via bisection (O(log L))

Where `||M − I||_F` is the **Frobenius norm** = `sqrt(Σᵢⱼ(Mᵢⱼ − Iᵢⱼ)²)`.

### 2.3 What GL(9) Enables

| Capability | SO(3) | GL(9) |
|------------|-------|-------|
| Dimension | 3 | 9 |
| Information preserved | Rotation only | Full intent (scaling, shear, rotation) |
| Holonomy × Alignment correlation | r = -0.045 (destroyed) | r measured to be > 0.01 |
| Fault isolation | O(log L) per cycle | Same — works at any dimension |
| Determinant check | Always 1 (rotation) | Non-zero → invertible |
| Plane rotation (2D subspace) | Only (x,y,z) dims | Any pair of CI facets |

### 2.4 Proof that 9D Preserves Information

The test in `zhc_gl9.rs` demonstrates:

```rust
fn test_gl9_vs_so3_preserves_information() {
    let v1 = IntentVector([1.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.0]);  // C4 Knowledge
    let v2 = IntentVector([1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.5]);  // C9 Stakes
    
    let sim_9d = v1.cosine_similarity(&v2);  // < 0.95 (distinguishable)
    let sim_3d = ...;                         // = 1.0 (identical — lose the difference!)
}
```

**9D distinguishes vectors that 3D makes identical.**

---

## 3. Adaptation for PLATO-NG

### 3.1 Current State

PLATO-NG's `core/conservation.py` uses scalar values γ and H, not matrices. The expert room input/output filters are algorithmic rules, not geometric transforms.

### 3.2 The Integration Path

PLATO-NG needs GL(9) at two levels:

#### Level 1: Expert Room Consensus (P0)

When multiple expert rooms process the same tile, their interpretations should form a consistent loop. Each expert's transformation of a tile can be modeled as a GL(9) matrix.

```
Input tile → [Expert A] → transformed_1 → [Expert B] → transformed_2 → [Expert C] → ...
consensus: product around cycle should ≈ identity
```

**Implementation:**
```python
# core/fleet_math/gl9.py — Python port of zhc_gl9.rs

class GL9Matrix:
    """9×9 matrix operating on 9D intent vectors."""
    
    @staticmethod
    def identity() -> "GL9Matrix":
        ...
    
    def multiply(self, other: "GL9Matrix") -> "GL9Matrix":
        ...
    
    def deviation(self) -> float:
        """Frobenius norm of (self - identity)."""
        ...
    
    def is_identity(self, tolerance: float = 0.5) -> bool:
        ...

class IntentVector:
    """9D intent vector across CI facets."""
    
    def cosine_similarity(self, other: "IntentVector") -> float:
        ...

class GL9Consensus:
    """GL(9) holonomy consensus for expert room cycles."""
    
    def check_consensus(self) -> GL9ConsensusResult:
        ...
    
    def locate_fault(self, cycle) -> Optional[int]:
        """Bisection fault isolation — O(log L)."""
        ...
```

#### Level 2: Conservation Law Integration (P1)

The existing conservation law `γ+H = 1.283 − 0.159·log(V)` operates on scalar aggregates. GL(9) provides the full matrix representation of these scalars:

```
γ_single = GL9Matrix.scaling([γ, γ, γ, γ, γ, γ, γ, γ, γ]) / 9
H_single = GL9Matrix.plane_rotation(0, 1, H * 2π)
```

Combined cycle holonomy should correlate with conservation law drift — when |Hol(γ) − I| increases, conservation compliance decreases.

#### Level 3: Governance Gate (P2)

The P5 gate (conservation law) can use GL(9) holonomy as a tie-breaker:

```python
def gl9_gate_check(tile, expert_cycle):
    """Gate check using GL(9) holonomy."""
    holonomy = compute_cycle_holonomy(expert_cycle)
    dev = holonomy.deviation()
    if dev > CONSERVATION_TOLERANCE:
        return (False, f"GL(9) holonomy violation: deviation={dev:.3f}")
    return (True, "")
```

---

## 4. Implementation in PLATO-NG

### Step 1: Create Python GL(9) module

```bash
# /tmp/plato-ng-repo/core/fleet_math/gl9.py
```

Port from `/tmp/holonomy-consensus/src/zhc_gl9.rs`:
- `GL9Matrix` class
- `IntentVector` class
- `GL9Consensus` class
- `pearson_correlation()` utility

**Pure Python, zero dependencies** (same as other fleet_math modules).

### Step 2: Wire into expert room processing

In `expertise/expert_rooms.py`:

```python
from core.fleet_math.gl9 import GL9Matrix, IntentVector, GL9Consensus

class GL9AwareExpertRoom(ExpertRoom):
    """Expert room that tracks GL(9) intent transforms."""
    
    def __init__(self, ...):
        super().__init__(...)
        self.intent_vector = IntentVector.uniform()
        self.transform_history = []  # GL9Matrix per interaction
    
    def process(self, input_tile):
        # 1. Compute transform applied by this expert
        transform = self._compute_transform(input_tile)
        
        # 2. Update intent vector
        self.intent_vector = transform.transform(self.intent_vector)
        
        # 3. Track transform
        self.transform_history.append(transform)
        
        return super().process(input_tile)
```

### Step 3: Add consensus check endpoint

```python
# POST /consensus/check
# Returns: { is_consistent, max_deviation, faulty_expert }
```

### Step 4: Test the GL(9) × PLATO-NG correlation

Verify that the PLATO-NG expert room cycle holonomy correlates with conservation law compliance:

```
H0: GL(9) holonomy deviation ~ conservation deviation
Expected: r > 0.5 (positive correlation — both measure consistency)
```

---

## 5. Integration with Expert Room Network

### 5.1 Standard Cycle Pattern

For the 9 expert rooms, define a standard processing cycle:

```
conservation → architect → tripartite → app-first → operator → 
game-designer → migration → tool-smith → hardware → back to conservation
```

Each expert's output is a GL(9) transform on the intent vector. The product around this cycle should ≈ identity.

### 5.2 Fault Localization

If holonomy deviation > tolerance (default 0.5), bisect the cycle to find the faulty expert:

```python
def locate_fault(cycle, tolerance=0.5):
    """O(log L) bisection to find the expert causing deviation."""
    left, right = 0, len(cycle)
    while right - left > 1:
        mid = (left + right) // 2
        left_holonomy = compute_cycle_holonomy(cycle[left:mid])
        if left_holonomy.deviation() > tolerance:
            right = mid
        else:
            left = mid
    return cycle[left]
```

---

## 6. Key Deliverables

| # | Deliverable | File | Priority |
|---|-------------|------|----------|
| 1 | Python port of `GL9Matrix` | `core/fleet_math/gl9.py` | P0 |
| 2 | Python port of `IntentVector` | `core/fleet_math/gl9.py` | P0 |
| 3 | Python port of `GL9Consensus` | `core/fleet_math/gl9.py` | P0 |
| 4 | Expert room GL(9) transform tracking | `expertise/expert_rooms.py` | P1 |
| 5 | Cycle consensus endpoint | `services/` | P1 |
| 6 | Governance gate integration | `core/conservation.py` | P2 |
| 7 | Correlation test | `tests/` | P2 |

---

## 7. Open Questions

1. **CI facet granularity**: Should each expert room's transform affect all 9 facets, or just the subset relevant to its domain?
   - *Recommendation:* All 9 facets, with domain-specific weighting via `intent_shear()`.

2. **Tolerance calibration**: Oracle1's default tolerance is 0.5 (from zhc_gl9.rs). Is this right for PLATO-NG?
   - *Recommendation:* Start with 0.5, calibrate empirically after 100+ expert room cycles.

3. **Rust ↔ Python parity**: Should PLATO-NG's GL(9) module be kept in sync with the Rust implementation?
   - *Recommendation:* Yes, but via shared tests (same math → same test vectors), not code generation.
