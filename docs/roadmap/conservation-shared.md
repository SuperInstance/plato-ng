# Conservation Law Constants — Shared Library Proposal

> **Phase 1, Task 4**: Extract conservation law constants from fleet-stack and create a shared library.
> Date: 2026-05-15

---

## 1. Current State of Conservation Constants

### 1.1 Where They Live

The conservation law constants exist in **one canonical source**: PLATO-NG's `core/conservation.py`.

```python
# /tmp/plato-ng-repo/core/conservation.py

# === Empirical Constants ===
SLOPE: float = -0.159
INTERCEPT: float = 1.283
MIN_PREDICTED_SUM: float = 1.5  # floor for V < 2 (edge case)
DEFAULT_THRESHOLD: float = 0.3  # 2σ for style coupling

# Per-coupling-type offsets
COUPLING_OFFSETS = {
    "topology": 0.4,
    "directed": 0.2,
}
```

### 1.2 fleet-stack Inspection

The fleet-stack repo at `/tmp/fleet-stack/` contains only a `docker-compose.yml` file that orchestrates PLATO + Router + MCP Bridge + Web Dashboard. **No conservation constants live there.**

The cross-pollinated fleet-stack at `/tmp/cross-pollinate/fleet-stack/` has the same structure — docker-compose orchestration only.

**Finding:** The conservation constants have never been extracted into the fleet-stack. They live exclusively in PLATO-NG's `core/conservation.py`.

### 1.3 Consumers of These Constants

| Consumer | Source | Status |
|----------|--------|--------|
| **PLATO-NG core** | `core/conservation.py` | ✅ Native |
| **Gates (P5)** | References `core.conservation` | ✅ Integrated |
| **Refiner** | References `core.conservation` | ✅ Integrated |
| **Conservation monitor** | References `core.conservation` | ✅ Integrated |
| **fleet-math v0.3.0** | Duplicates constants in `types.py` | ⚠️ Stale copy |
| **fleet-stack** | ❌ Not present | ❌ Missing |
| **Holonomy-consensus** | ❌ Not present | ❌ Missing |
| **Fleet health monitor** | Unknown | ❓ Unknown |

---

## 2. The Proposal: `conservation-constants` Shared Library

### 2.1 Design Goals

1. **Single source of truth** for the conservation law constants
2. **Language-agnostic** — readable by Python, Rust, TypeScript, Go
3. **Versioned** — constants change only with explicit version bumps
4. **Self-documenting** — provenance, R², sample size, timestamp
5. **Zero-dependency** — no runtime library required

### 2.2 Format: JSON Schema

```json
{
  "$schema": "conservation-constants-v1.schema.json",
  "version": "1.0.0",
  "updated": "2026-05-15",
  "experiment": {
    "samples": 5000,
    "V_range": [3, 200],
    "R_squared": 0.9602,
    "std_error": 0.003
  },
  "law": {
    "formula": "γ + H = INTERCEPT + SLOPE × log(V) + COUPLING_OFFSET",
    "INTERCEPT": 1.283,
    "SLOPE": -0.159,
    "MIN_PREDICTED_SUM": 1.5
  },
  "thresholds": {
    "style": 0.3,
    "topology": 0.03,
    "directed": 0.08,
    "mixed": 0.08
  },
  "coupling_offsets": {
    "style": 0.0,
    "topology": 0.4,
    "directed": 0.2,
    "mixed": null
  },
  "expected_ranges": {
    "V_3":  {"style": [0.687, 1.367], "topology": [1.087, 1.327]},
    "V_5":  {"style": [0.627, 1.307], "topology": [1.027, 1.267]},
    "V_10": {"style": [0.573, 1.253], "topology": [0.973, 1.213]},
    "V_20": {"style": [0.518, 1.198], "topology": [0.918, 1.158]},
    "V_30": {"style": [0.477, 1.157], "topology": [0.877, 1.117]},
    "V_50": {"style": [0.426, 1.106], "topology": [0.826, 1.066]},
    "V_100":{"style": [0.349, 1.029], "topology": [0.749, 0.989]}
  }
}
```

### 2.3 Repository Structure

```
fleet-stack/constants/
  conservation-v1.json       — Canonical constant definitions
  conservation-v1.schema.json — JSON Schema
  CHANGELOG.md               — Version history of constant changes
  generators/
    gen_python.py            — Generate Python module from JSON
    gen_rust.rs              — Generate Rust constants
    gen_typescript.ts        — Generate TypeScript constants
  tests/
    test_python.py           — Verify Python output matches JSON
    test_rust.rs             — Verify Rust output matches JSON
    test_typescript.ts       — Verify TypeScript output matches JSON
```

### 2.4 Generated Language Modules

Each consumer gets a generated constants file that never drifts from the JSON source:

**Python** (`pip install fleet-stack-constants` or local import):
```python
# auto-generated from conservation-v1.json
# DO NOT EDIT — regenerate from the JSON source
SLOPE = -0.159
INTERCEPT = 1.283
R_SQUARED = 0.9602
SAMPLES = 5000
```

**Rust** (`cargo add fleet-stack-constants`):
```rust
pub const SLOPE: f64 = -0.159;
pub const INTERCEPT: f64 = 1.283;
pub const R_SQUARED: f64 = 0.9602;
```

**TypeScript/JavaScript** (`npm install @superinstance/fleet-stack-constants`):
```typescript
export const SLOPE = -0.159;
export const INTERCEPT = 1.283;
export const R_SQUARED = 0.9602;
```

---

## 3. Migration Plan

### Phase A: Extract to JSON (this sprint)

1. Create `fleet-stack/constants/` directory in the fleet-stack repo
2. Write `conservation-v1.json` with current constants
3. Write `conservation-v1.schema.json`
4. Generate `gen_python.py` generator
5. Regenerate `core/conservation.py` to import from the JSON source

**Effort:** ~2 hours

### Phase B: Wire into consumers (next sprint)

1. PLATO-NG `core/conservation.py` → reads `conservation-v1.json`
2. fleet-math v0.3.0 `types.py` → replaces hardcoded BASELINES with JSON import
3. fleet-stack docker-compose → mounts `constants/` volume
4. Holonomy-consensus Rust → generates constants from JSON at build time

**Effort:** ~3 hours

### Phase C: Automated drift detection

1. CI step: verify generated constants match JSON source
2. CI step: verify test vectors use current constants
3. Pre-commit hook: regenerate if JSON changes

**Effort:** ~1 hour

---

## 4. Constants Currently in Duplicate

The following constants are **duplicated** across repositories:

| Constant | Value | In `conservation.py` | In `fleet-math types.py` | In `holonomy-consensus` |
|----------|-------|----------------------|--------------------------|------------------------|
| SLOPE | -0.159 | ✅ | ❌ (different formula) | ❌ |
| INTERCEPT | 1.283 | ✅ | ❌ (0.870) | ❌ |
| styles baseline V=30 | 0.807 | ✅ | 0.807 (matches) | ❌ |
| topology baseline V=30 | 1.232 | ✅ | 1.232 (matches) | ❌ |
| directed baseline V=30 | 0.995 | ❌ | 0.995 | ❌ |
| mixed baseline V=30 | 0.889 | ❌ | 0.889 | ❌ |
| DEFAULT_THRESHOLD | 0.3 | ✅ | ❌ | ❌ |
| coupling_offsets | {dict} | ✅ | ❌ | ❌ |

The `fleet-math types.py` baselines partially duplicate the conservation law but use a different formula (`0.870 - 0.232 / log(V)`) instead of the canonical `1.283 - 0.159 * log(V)`. **This is a drift source.**

---

## 5. Constant Change Protocol

When experimental data revises a constant:

1. Update `conservation-v1.json` → bump version field
2. Add entry to `CHANGELOG.md`
3. Run generators → update all language modules
4. Run integration tests → verify all consumers still pass
5. Tag release (`v1.0.1`, etc.)

### Versioning Scheme

| Bump | When | Example |
|------|------|---------|
| Major | Formula changes | `1.283 → 1.301` |
| Minor | New coupling types | Adding `"fractional"` offset |
| Patch | Precision improvements | `-0.159 → -0.1593` |

---

## 6. Key Deliverables

| # | Deliverable | Location | Priority |
|---|-------------|----------|----------|
| 1 | `conservation-v1.json` | `fleet-stack/constants/` | P0 |
| 2 | `conservation-v1.schema.json` | `fleet-stack/constants/` | P0 |
| 3 | `gen_python.py` generator | `fleet-stack/constants/generators/` | P0 |
| 4 | PLATO-NG `core/conservation.py` refactored | `core/conservation.py` | P0 |
| 5 | `CHANGELOG.md` | `fleet-stack/constants/` | P1 |
| 6 | Rust generator | `fleet-stack/constants/generators/` | P2 |
| 7 | TypeScript generator | `fleet-stack/constants/generators/` | P2 |
| 8 | CI drift detection | `.github/workflows/` | P3 |
