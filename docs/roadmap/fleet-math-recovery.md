# Fleet-Math Recovery Plan

> **Phase 1, Task 2**: Port v0.1.0 constraint math from fleet-math-py into PLATO-NG core.
> Date: 2026-05-15

---

## 1. The Situation

### 1.1 Original v0.1.0 (repo — `/home/ubuntu/superinstance/fleet-math-py/`)

Contains the complete **constraint mathematics** that PLATO-NG needs:

| Module | File | Classes/Functions | Dependencies |
|--------|------|-------------------|--------------|
| **zhc** | `fleet_math/zhc.py` | `ConstraintGraph`, `check_consensus()`, `fundamental_cycles()`, `holonomy()` | **stdlib only** |
| **h1** | `fleet_math/h1.py` | `betti_1()`, `emergence_severity()`, `detect_emergence()`, `connected_components()` | **stdlib only** |
| **laman** | `fleet_math/laman.py` | `is_rigid()`, `is_minimally_rigid()`, `rigid_margin()` | **stdlib only** |
| **field** | `fleet_math/field.py` | `Field`, `embed()`, `read()`, `gradients()`, `gaps()` | **stdlib only** |

**Key fact:** Zero external dependencies. Pure Python stdlib. ~450 lines total.

### 1.2 Published v0.2.0 (PyPI — removed modules)

```python
# fleet_math/health.py only — FleetHealthMetric, coupling_entropy, etc.
# No zhc, h1, laman, field
```

### 1.3 Published v0.3.0 (PyPI — numpy-only, different direction)

```python
# fleet_math/__init__.py — EisensteinLattice, PenroseEncoder, CouplingAnalysis, JEPA losses
# fleet_math/health.py — FleetHealthMetric (kept from v0.2.0)
# fleet_math/types.py — TypeAwareHealthMetric (new)
# Dependency: numpy (new)
```

### 1.4 What was removed between v0.1.0 → v0.2.0

Everything constraint-related was stripped:
- `ConstraintGraph` — weighted graph with holonomy cycle checking
- `fundamental_cycles()` — spanning tree → cycle basis
- `holonomy()` — cycle holonomy = product of edge weights
- `check_consensus()` — zero holonomy verification
- `Betti_1` — topological complexity metric (E−V+C)
- `emergence_severity` — ε = β₁/(V−2) − 1
- `Laman rigidity` — E ≥ 2V−3 necessary condition
- `Field` — 2D inverse-distance weighted interpolation
- `gradients()` / `gaps()` — field derivative and density analysis

---

## 2. Why This Matters for PLATO-NG

PLATO-NG's expert rooms and core services depend on these constraint mathematics:

| PLATO-NG Feature | Requires fleet-math module |
|------------------|---------------------------|
| **Conservation Scientist** → cycle verification | `zhc.py` — fundamental cycles, holonomy |
| **Tripartite Engineer** → convergence detection | `h1.py` — emergence, connected components |
| **Game Designer** → strategy networks | `laman.py` — rigidity of strategy graphs |
| **Tool Smith** → continuous integration | `field.py` — field interpolation for tool output spaces |
| **Platform Operator** → topology monitoring | `h1.py` — Betti number, component tracking |
| **Loop Room Architect** → harness structure | `laman.py` — minimal rigidity check for agent graphs |
| **Governance gates** | `zhc.py` — consensus verification |
| **Conservation law monitoring** | `h1.py` — emergence detection for drift |

Without these modules, PLATO-NG cannot:
- Verify cycle consistency across expert rooms
- Detect emergent patterns in agent networks
- Certify graph rigidity for safety-critical paths
- Interpolate constraint fields across tool outputs

---

## 3. Recovery Plan

### Option A: Import and wrap v0.1.0 (RECOMMENDED — immediate)

**What:** Copy v0.1.0 source into PLATO-NG as its own modules.

```
plato-ng/core/fleet_math/
  __init__.py   — re-export with PLATO-NG context
  zhc.py        — ConstraintGraph, check_consensus
  h1.py         — betti_1, emergence
  laman.py      — is_rigid, rigid_margin
  field.py      — Field, gradients, gaps
```

**Rationale:**
- The v0.1.0 source (still in the workspace at `/home/ubuntu/superinstance/fleet-math-py/`) contains the originals
- Pure Python stdlib — zero external dependencies
- PLATO-NG already excludes numpy (`setup.py` has no numpy dependency)
- Avoids depending on PyPI package that removed these modules

**Implementation:**
```bash
cp /home/ubuntu/superinstance/fleet-math-py/fleet_math/{zhc,h1,laman,field}.py /tmp/plato-ng-repo/core/fleet_math/
```

~5 minutes of work.

### Option B: Reference via pip v0.1.0 (worse — pinned to removed version)

**What:** Pin `fleet-math==0.1.0` in requirements.txt.

**Problem:** v0.1.0 is still the installed version in the workspace (`pip show fleet-math → Version: 0.1.0`). But:
- The published v0.1.0 wheel on PyPI may differ from the repo
- Future `pip install fleet-math` will get v0.3.0 (stripped)
- Package maintainers could delete v0.1.0 wheels
- Adds a fragile external dependency

### Option C: Submit them back to fleet-math (longer — upstream fix)

**What:** PR to fleet-math-py repo restoring zhc, h1, laman, field.

**Advantage:** Fixes it for all fleet consumers.
**Disadvantage:** Doesn't help PLATO-NG today. Takes hours of coordination.

---

## 4. Immediate Recovery Steps

### Step 1: Copy v0.1.0 modules into PLATO-NG

```bash
mkdir -p /tmp/plato-ng-repo/core/fleet_math
cp /home/ubuntu/superinstance/fleet-math-py/fleet_math/{zhc,h1,laman,field}.py /tmp/plato-ng-repo/core/fleet_math/
```

### Step 2: Adapt __init__.py for PLATO-NG context

```python
# core/fleet_math/__init__.py
"""PLATO-NG Fleet Math — recovered from fleet-math-py v0.1.0.

These modules were REMOVED from the published fleet-math package (v0.2.0+).
They are preserved here under PLATO-NG because the constraint mathematics
(holonomy, emergence, rigidity, field interpolation) are required for
expert room operation, governance gates, and conservation monitoring.

Original: SuperInstance/fleet-math-py v0.1.0 (repo)
"""

from .zhc import ConstraintGraph
from .h1 import betti_1, emergence_severity, detect_emergence, connected_components
from .laman import is_rigid, is_minimally_rigid, rigid_margin
from .field import Field

__all__ = [
    "ConstraintGraph",
    "betti_1", "emergence_severity", "detect_emergence", "connected_components",
    "is_rigid", "is_minimally_rigid", "rigid_margin",
    "Field",
]
```

### Step 3: Wire into expert rooms

```python
# In expertise/expert_rooms.py or core/services/
from core.fleet_math import ConstraintGraph, betti_1, is_rigid, Field
```

### Step 4: Add integration tests

```python
# tests/test_fleet_math_integration.py
def test_conservation_scientist_cycle_check():
    """The Conservation Scientist expert room uses zhc to verify cycles."""
    g = ConstraintGraph()
    g.add_edge("tile_A", "tile_B", 0.8)
    g.add_edge("tile_B", "tile_C", 1.2)
    g.add_edge("tile_C", "tile_A", 1.042)  # 0.8*1.2*1.042 ≈ 1.0
    consensus, violations = g.check_consensus()
    assert consensus
```

---

## 5. Long-term Resolution

1. **Upstream fix**: Create a PR to `fleet-math-py` that adds `fleet_math/core/` sub-module preserving zhc, h1, laman, field as stdlib-only modules
2. **Version bump**: Release `fleet-math` v0.4.0 with constraint modules restored
3. **Migration**: Once v0.4.0 is published, PLATO-NG can optionally use `pip install fleet-math[core]==0.4.0` instead of maintaining its own copy
4. **Duplicate → dependency**: Replace PLATO-NG's local copy with PyPI import when stable

---

## 6. Comparison: v0.1.0 repo vs v0.3.0 PyPI

| Feature | v0.1.0 (repo) | v0.3.0 (PyPI) | Status |
|---------|---------------|----------------|--------|
| ConstraintGraph | ✅ | ❌ | **STRIPPED** |
| check_consensus | ✅ | ❌ | **STRIPPED** |
| fundamental_cycles | ✅ | ❌ | **STRIPPED** |
| betti_1 | ✅ | ❌ | **STRIPPED** |
| emergence_severity | ✅ | ❌ | **STRIPPED** |
| detect_emergence | ✅ | ❌ | **STRIPPED** |
| is_rigid | ✅ | ❌ | **STRIPPED** |
| is_minimally_rigid | ✅ | ❌ | **STRIPPED** |
| rigid_margin | ✅ | ❌ | **STRIPPED** |
| Field interpolation | ✅ | ❌ | **STRIPPED** |
| gradients/gaps | ✅ | ❌ | **STRIPPED** |
| EisensteinLattice | ❌ | ✅ | New (numpy) |
| PenroseEncoder | ❌ | ✅ | New (numpy) |
| CouplingAnalysis | ❌ | ✅ | New (numpy) |
| FleetHealthMetric | ❌ | ✅ | New (numpy) |
| Dependencies | stdlib | numpy | Changed |

**Conclusion:** v0.1.0 and v0.3.0 are effectively different libraries with different APIs and different dependencies. PLATO-NG needs the v0.1.0 constraint modules. Recovery via local copy is the correct approach.
