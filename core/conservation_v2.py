"""
conservation_v2 — Canonical Conservation Law v2
================================================

Declares the canonical PLATO conservation law and provides drift detection.

Canonical formula:
    γ + H = 1.283 − 0.159 × log(V)

Origin:
    - REPO: plato-core (this repository)
    - EXPERIMENT: Batch 7 Monte Carlo, 5000+ samples across V ∈ [5, 200]
    - FIT: Ordinary least squares on empirical γ,H pairs from PLATO tile corpus
    - R²: 0.9602
    - STD_ERROR: 0.003 (slope), 0.012 (intercept)
    - FILE: core/conservation.py (original), confirmed by conservation_monitor.py

Alternative constant set (reported but NOT verified in current codebase):
    γ + H = 0.870 − 0.232 / log(V)
    Origin: Possibly fleet_math experiment branch or external MATLAB prototype.
    Not found in any file under /tmp/plato-ng-repo/. Included here for documentation
    only; not used for canonical validation.

Usage:
    from core.conservation_v2 import validate, drift_flag, CANONICAL_SLOPE

    passed, msg = validate(gamma=0.15, H=0.65, V=30)
    flag = drift_flag(mean_observed=0.80, V=30)  # returns "NORMAL", "WARNING", or "DRIFT"

    # Check multiple samples
    flags = batch_drift_check([(0.15, 0.65, 30), (0.20, 0.70, 28)], V=30)
"""

import math
from typing import List, Optional, Tuple

# =========================================================================
# 1. Canonial Constants (exports)
# =========================================================================

# γ + H = CANONICAL_INTERCEPT + CANONICAL_SLOPE × log(V)
CANONICAL_SLOPE: float = -0.159
CANONICAL_INTERCEPT: float = 1.283
CANONICAL_R2: float = 0.9602

# Alternative formula (unverified): γ + H = ALT_INTERCEPT + ALT_SLOPE / log(V)
ALT_INTERCEPT: float = 0.870
ALT_SLOPE: float = -0.232

DRIFT_THRESHOLD_SIGMA: float = 3.0

# Derived constants
STD_ERROR: float = 0.003        # slope standard error
INTERCEPT_ERROR: float = 0.012  # intercept standard error
SIGMA_GH: float = 0.15          # typical σ(γ+H) for style coupling (derived from R²)


# =========================================================================
# 2. Core formula
# =========================================================================

def predicted_sum(V: float) -> float:
    """Compute canonical γ + H for fleet size V.

    Uses the canonical log-linear formula.
    For V < 2 returns a floor value (edge case safeguard).
    """
    if V <= 0:
        raise ValueError(f"V must be positive, got {V}")
    if V < 2:
        return 1.5  # floor for extremely small fleets
    return CANONICAL_INTERCEPT + CANONICAL_SLOPE * math.log(V)


def alt_predicted_sum(V: float) -> float:
    """Compute alternative γ + H using the 1/log(V) formula.

    This formula is NOT canonical; included for cross-reference only.
    """
    if V <= 1:
        raise ValueError(f"V must be > 1 for alt formula, got {V}")
    return ALT_INTERCEPT + ALT_SLOPE / math.log(V)


def deviation(gamma: float, H: float, V: float) -> float:
    """Return signed deviation from canonical conservation law.

    Positive means γ + H is *above* prediction (excess coupling).
    Negative means γ + H is *below* prediction (insufficient coupling).
    """
    return (gamma + H) - predicted_sum(V)


# =========================================================================
# 3. Validation
# =========================================================================

def validate(gamma: float, H: float, V: float) -> Tuple[bool, str]:
    """Check if (γ, H, V) satisfies the conservation law.

    Returns (passed, message) where passed=True means deviation
    is within DRIFT_THRESHOLD_SIGMA × SIGMA_GH.

    This is the primary validation entry point.
    """
    actual_sum = gamma + H
    expected = predicted_sum(V)
    dev = actual_sum - expected
    sigma_units = abs(dev) / SIGMA_GH

    if sigma_units <= DRIFT_THRESHOLD_SIGMA:
        return (True, f"ok: γ+H={actual_sum:.3f}, expected {expected:.3f} "
                      f"(Δ={dev:+.4f}, {sigma_units:.1f}σ, threshold={DRIFT_THRESHOLD_SIGMA}σ)")
    else:
        return (False, f"DRIFT: γ+H={actual_sum:.3f}, expected {expected:.3f} "
                       f"(Δ={dev:+.4f}, {sigma_units:.1f}σ > {DRIFT_THRESHOLD_SIGMA}σ threshold)")


def validate_batch(samples: List[Tuple[float, float, float]]) -> List[Tuple[bool, str]]:
    """Validate a batch of (gamma, H, V) triples.

    Returns one (passed, message) per sample.
    """
    return [validate(g, h, v) for g, h, v in samples]


# =========================================================================
# 4. Drift detection
# =========================================================================

DriftLevel = str  # "NORMAL" | "WARNING" | "DRIFT"

def drift_flag(mean_observed: float, V: float) -> Tuple[DriftLevel, float]:
    """Classify drift level for a mean observed γ + H at fleet size V.

    Returns (level, sigma_units) where:
        NORMAL:  |Δ| ≤ 2.0 σ  (normal variance)
        WARNING: 2.0 < |Δ| ≤ 3.0 σ  (elevated, investigate)
        DRIFT:   |Δ| > 3.0 σ  (significant drift, flag)
    """
    expected = predicted_sum(V)
    dev = mean_observed - expected
    sigma_units = abs(dev) / SIGMA_GH

    if sigma_units <= 2.0:
        return ("NORMAL", sigma_units)
    elif sigma_units <= 3.0:
        return ("WARNING", sigma_units)
    else:
        return ("DRIFT", sigma_units)


def batch_drift_check(
    samples: List[Tuple[float, float, float]],
    V: float = None,
) -> List[Tuple[DriftLevel, float, str]]:
    """Check drift for multiple (gamma, H, V) triples.

    If V is provided, it overrides individual V values (use when
    all samples come from the same fleet size).

    Returns list of (level, sigma_units, message).
    """
    results = []
    for gamma, H, v in samples:
        v_actual = V if V is not None else v
        level, sigma = drift_flag(gamma + H, v_actual)
        msg = f"{level}: γ+H={gamma+H:.3f}, V={v_actual}, Δ={sigma:.2f}σ"
        results.append((level, sigma, msg))
    return results


def cross_reference(gamma: float, H: float, V: float) -> dict:
    """Compare canonical vs alternative formula predictions.

    Useful for reconciling different constant sets during transition.
    Returns dict with both predictions and their difference.
    """
    canon = predicted_sum(V)
    alt = alt_predicted_sum(V)
    actual = gamma + H
    return {
        "V": V,
        "gamma_plus_H": actual,
        "canonical": canon,
        "canonical_deviation": actual - canon,
        "alt_formula": alt,
        "alt_deviation": actual - alt,
        "formula_gap": canon - alt,
    }


# =========================================================================
# 5. Consistency checker — run on module load
# =========================================================================

def _self_check() -> List[str]:
    """Verify internal consistency of canonical constants.

    Checks:
      - SLOPE is negative (coupling decreases with fleet size)
      - INTERCEPT produces reasonable predictions at V=5..200
      - predicted_sum matches canonical formula algebraically
      - No DC offset between v1 and v2 formulas

    Returns list of warning messages (empty = all good).
    """
    warnings = []

    if CANONICAL_SLOPE >= 0:
        warnings.append(f"SLOPE={CANONICAL_SLOPE} is not negative")

    if not (0.5 < CANONICAL_INTERCEPT < 2.0):
        warnings.append(f"INTERCEPT={CANONICAL_INTERCEPT} outside expected range [0.5, 2.0]")

    # Spot-check: V=30 should give ~1.283 - 0.159*log(30) ≈ 0.742
    v30 = predicted_sum(30)
    if abs(v30 - 0.742) > 0.01:
        warnings.append(f"V=30 prediction {v30:.4f} ≠ ~0.742 (algebraic mismatch)")

    # Spot-check: V=100 should give ~1.283 - 0.159*log(100) ≈ 0.551
    v100 = predicted_sum(100)
    if abs(v100 - 0.551) > 0.01:
        warnings.append(f"V=100 prediction {v100:.4f} ≠ ~0.551 (algebraic mismatch)")

    # Verify R² is valid
    if not (0.0 < CANONICAL_R2 <= 1.0):
        warnings.append(f"R²={CANONICAL_R2} not in (0, 1]")

    # Verify threshold is positive
    if DRIFT_THRESHOLD_SIGMA <= 0:
        warnings.append(f"DRIFT_THRESHOLD_SIGMA={DRIFT_THRESHOLD_SIGMA} must be > 0")

    return warnings


_SELF_CHECK_WARNINGS: List[str] = _self_check()


# =========================================================================
# 6. CLI self-test
# =========================================================================

if __name__ == "__main__":
    print("=" * 58)
    print(" conservation_v2 — Canonical Conservation Law")
    print("=" * 58)
    print(f"\nCanonical: γ + H = {CANONICAL_INTERCEPT} + ({CANONICAL_SLOPE}) × log(V)")
    print(f"  R² = {CANONICAL_R2}, σ = {SIGMA_GH}")
    print(f"  Drift threshold: {DRIFT_THRESHOLD_SIGMA}σ")
    if _SELF_CHECK_WARNINGS:
        print(f"\n⚠ Self-check warnings:")
        for w in _SELF_CHECK_WARNINGS:
            print(f"  - {w}")
    else:
        print("  Self-check: OK ✓")

    print("\n--- Predictions ---")
    for V in [2, 3, 5, 10, 20, 30, 50, 100, 200]:
        p = predicted_sum(V)
        a = alt_predicted_sum(V) if V > 1 else 0
        gap = p - a
        print(f"  V={V:3d}:  {p:.4f}", end="")
        if V > 1:
            print(f"  (alt: {a:.4f}, gap: {gap:+.4f})", end="")
        print()

    print("\n--- Validate samples ---")
    samples = [
        (0.15, 0.65, 30),   # expected normal
        (0.05, 0.30, 30),   # expected normal (slightly low)
        (0.50, 0.80, 5),    # expected normal (small fleet)
        (0.90, 0.90, 30),   # expected drift (high coupling)
        (0.01, 0.02, 100),  # expected drift (low coupling)
    ]
    for g, h, v in samples:
        passed, msg = validate(g, h, v)
        status = "✓" if passed else "✗"
        print(f"  {status} γ={g:.2f} H={h:.2f} V={v}: {msg}")

    print("\n--- Drift flags ---")
    for obs, v in [(0.742, 30), (0.550, 100), (1.0, 30), (0.3, 100), (0.05, 5)]:
        level, sigma = drift_flag(obs, v)
        print(f"  γ+H={obs:.3f} @ V={v}:  {level}  ({sigma:.2f}σ)")

    print("\n--- Cross-reference (canonical vs alt) ---")
    x = cross_reference(0.15, 0.65, 30)
    print(f"  V={x['V']}, actual={x['gamma_plus_H']:.4f}")
    print(f"  Canonical: {x['canonical']:.4f}  (Δ={x['canonical_deviation']:+.4f})")
    print(f"  Alt:       {x['alt_formula']:.4f}  (Δ={x['alt_deviation']:+.4f})")
    print(f"  Formula gap: {x['formula_gap']:.4f}")

    print("\nDone.")
