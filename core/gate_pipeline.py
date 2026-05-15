"""GatePipeline — multi-stage tile verification for PLATO-NG.

Stages: PRM → Conservation → Governance → Persist

Each gate returns (pass: bool, reason: str, anomaly_type: str).
The pipeline halts on first failure; only fully passed tiles reach Persist.

Conservation gate uses the empirical law:
    γ + H = 1.283 + (-0.159) × log(V)
with ±3σ tolerance (99.7% CI, z = 3).
"""

import math
import logging
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

from .conservation import predicted_sum, deviation, is_conserved, CouplingType

logger = logging.getLogger(__name__)

# === Anomaly Types ===
class AnomalyType(str, Enum):
    """Four canonical anomaly types detected by the gate pipeline."""
    SPURIOUS_ENTROPY = "SPURIOUS_ENTROPY"
    COLLAPSE_MODE = "COLLAPSE_MODE"
    ENTROPY_CLIFF = "ENTROPY_CLIFF"
    FORGED_METADATA = "FORGED_METADATA"

# === Default tolerances ===
# ±3σ threshold for conservation gate (99.7% CI, z=3)
CONSERVATION_SIGMA: float = 3.0
# Per-coupling-type σ values (from Batch 7 experiments)
SIGMA_BY_COUPLING: Dict[CouplingType, float] = {
    "style": 0.15,
    "topology": 0.03,
    "directed": 0.08,
    "mixed": 0.10,
}
PRM_MIN_REWARD: float = 0.10  # tiles below this reward are pruned


# === Gate Stage Functions ===

def _prm_gate(tile: Dict[str, Any]) -> Tuple[bool, str, Optional[str]]:
    """PRM gate: reject tiles with insufficient reward score.
    
    Anomaly type: SPURIOUS_ENTROPY — tile carries noise without signal.
    """
    reward = tile.get("reward", 0.0)
    if reward >= 1.0:
        return (True, "", None)
    if reward < PRM_MIN_REWARD:
        return (False, f"PRM reward too low: {reward:.3f} < {PRM_MIN_REWARD}", AnomalyType.SPURIOUS_ENTROPY)
    return (True, "", None)


def _conservation_gate(
    tile: Dict[str, Any],
    coupling_type: CouplingType = "style",
    sigma_threshold: float = CONSERVATION_SIGMA,
) -> Tuple[bool, str, Optional[str]]:
    """Conservation gate: verify γ+H against the empirical conservation law.
    
    The law: γ + H = 1.283 + (-0.159) × log(V)
    Bounds: [pred - sigma_threshold * σ, pred + sigma_threshold * σ]
    
    Anomaly types:
      - SPURIOUS_ENTROPY:  H is high relative to γ (excess noise)
      - COLLAPSE_MODE:     γ or H are near-zero (agent collapse)
      - ENTROPY_CLIFF:     γ+H is high AND decreasing across consecutive tiles
      - FORGED_METADATA:   γ, H, or V have impossible values
    """
    meta = tile.get("_meta", {})
    gamma = meta.get("gamma")
    H = meta.get("H")
    V = meta.get("V")

    # --- Missing metadata: check content-estimated values if available ---
    if gamma is None or H is None or V is None:
        content = tile.get("answer", "")
        if isinstance(content, str) and gamma is None and H is None and V is None:
            return (False, "missing _meta (gamma, H, V) — cannot verify conservation",
                    AnomalyType.FORGED_METADATA)
        return (False, f"incomplete _meta: gamma={gamma}, H={H}, V={V}",
                AnomalyType.FORGED_METADATA)

    # --- Sanity checks for FORGED_METADATA ---
    if V is not None and (not isinstance(V, (int, float)) or V <= 0):
        return (False, f"V must be positive, got {V}", AnomalyType.FORGED_METADATA)
    if gamma is not None and (gamma < 0 or gamma > 2):
        return (False, f"gamma out of range [0, 2]: {gamma}", AnomalyType.FORGED_METADATA)
    if H is not None and (H < 0 or H > 2):
        return (False, f"H out of range [0, 2]: {H}", AnomalyType.FORGED_METADATA)

    V_float = float(V)
    sigma = SIGMA_BY_COUPLING.get(coupling_type, 0.15)
    pred = predicted_sum(V_float, coupling_type)
    actual = gamma + H

    lower_bound = pred - sigma_threshold * sigma
    upper_bound = pred + sigma_threshold * sigma

    if actual < lower_bound:
        # Sum is too low — agent collapse or excessive compression
        if gamma < 0.02 or H < 0.02:
            return (False, f"conservation violation: γ+H={actual:.3f} < {lower_bound:.3f} "
                    f"(expected ≈{pred:.3f}) — gamma or H near-zero",
                    AnomalyType.COLLAPSE_MODE)
        return (False, f"conservation violation: γ+H={actual:.3f} < {lower_bound:.3f} "
                f"(expected ≈{pred:.3f})",
                AnomalyType.COLLAPSE_MODE)

    elif actual > upper_bound:
        # Sum is too high — excess entropy
        if H > 1.2:
            return (False, f"conservation violation: γ+H={actual:.3f} > {upper_bound:.3f} "
                    f"(expected ≈{pred:.3f}) — anomalously high H ({H:.2f})",
                    AnomalyType.SPURIOUS_ENTROPY)

        # Check entropy cliff: high sum that's decreasing across recent tiles
        recent_sums = meta.get("recent_sums", [])
        if len(recent_sums) >= 3 and all(recent_sums[i] > recent_sums[i+1] for i in range(len(recent_sums)-1)):
            return (False, f"conservation violation: γ+H={actual:.3f} > {upper_bound:.3f} "
                    f"with monotonic decrease across {len(recent_sums)} tiles",
                    AnomalyType.ENTROPY_CLIFF)

        return (False, f"conservation violation: γ+H={actual:.3f} > {upper_bound:.3f} "
                f"(expected ≈{pred:.3f})",
                AnomalyType.SPURIOUS_ENTROPY)

    return (True, "", None)


def _governance_gate(tile: Dict[str, Any]) -> Tuple[bool, str, Optional[str]]:
    """Governance gate: check role-based permissions on tile operations.
    
    Checks:
      - `_meta.role` is a known role
      - `_meta.action` is permitted for that role
    """
    meta = tile.get("_meta", {})
    role = meta.get("role", "human")
    action = meta.get("action", "write")

    known_roles = {"human", "agent", "refiner", "observer", "system"}
    allowed_actions = {
        "human": {"read", "write", "delete", "admin"},
        "agent": {"read", "write"},
        "refiner": {"read", "write", "patch"},
        "observer": {"read"},
        "system": {"read", "write", "delete", "admin", "patch"},
    }

    if role not in known_roles:
        return (False, f"unknown role: {role}", AnomalyType.FORGED_METADATA)
    if action not in allowed_actions.get(role, set()):
        return (False, f"role '{role}' not permitted action '{action}'", None)
    return (True, "", None)


# === Pipeline ===

class GatePipeline:
    """Multi-stage tile verification pipeline.
    
    Stages execute in order:
      1. PRM         — reject noise with low reward
      2. Conservation — reject conservation law violations
      3. Governance   — reject unauthorized operations
      4. Persist      — final stage (always passes, logs summary)
    
    Attributes:
        coupling_type: Coupling type for conservation formula.
        sigma_threshold: Number of sigma for conservation bounds (default 3.0).
        stages: Ordered list of stage names.
    """

    def __init__(
        self,
        coupling_type: CouplingType = "style",
        sigma_threshold: float = CONSERVATION_SIGMA,
    ):
        self.coupling_type = coupling_type
        self.sigma_threshold = sigma_threshold
        self.stages = ["PRM", "Conservation", "Governance", "Persist"]
        self._stats: Dict[str, int] = {"passed": 0, "failed": 0, "total": 0}

    def check_tile(self, tile: Dict[str, Any]) -> Tuple[bool, str, str]:
        """Run all pipeline stages on a single tile.
        
        Args:
            tile: PLATO tile dict with _meta and reward fields.
            
        Returns:
            (pass: bool, reason: str, anomaly_type: str)
            - pass=True: all gates passed, tile reaches Persist
            - pass=False: gate failed, reason and anomaly_type identify the issue
        """
        self._stats["total"] += 1

        # Stage 1: PRM
        passed, reason, anomaly = _prm_gate(tile)
        if not passed:
            self._stats["failed"] += 1
            return (False, f"[PRM] {reason}", anomaly or "UNKNOWN")

        # Stage 2: Conservation
        passed, reason, anomaly = _conservation_gate(tile, self.coupling_type, self.sigma_threshold)
        if not passed:
            self._stats["failed"] += 1
            return (False, f"[Conservation] {reason}", anomaly or "UNKNOWN")

        # Stage 3: Governance
        passed, reason, anomaly = _governance_gate(tile)
        if not passed:
            self._stats["failed"] += 1
            return (False, f"[Governance] {reason}", anomaly or "UNKNOWN")

        # Stage 4: Persist
        self._stats["passed"] += 1
        return (True, "[Persist] tile accepted", "NONE")

    def check_tiles(self, tiles: List[Dict[str, Any]]) -> List[Tuple[bool, str, str]]:
        """Run pipeline on a batch of tiles."""
        return [self.check_tile(t) for t in tiles]

    def stats(self) -> Dict[str, int]:
        """Return pipeline statistics."""
        return dict(self._stats)

    def reset_stats(self) -> None:
        """Reset pipeline statistics."""
        self._stats = {"passed": 0, "failed": 0, "total": 0}


# === Example Usage ===
if __name__ == "__main__":
    import json

    pipeline = GatePipeline(sigma_threshold=3.0)

    # Example 1: Normal tile (should pass)
    good_tile = {
        "_meta": {"gamma": 0.15, "H": 0.65, "V": 30, "role": "agent", "action": "write"},
        "reward": 0.85,
        "question": "What is the fleet alignment?",
        "answer": "The fleet exhibits constitutional coherence at V=30.",
    }

    # Example 2: Conservation violation (H too high)
    high_entropy_tile = {
        "_meta": {"gamma": 0.15, "H": 1.85, "V": 30, "role": "agent", "action": "write"},
        "reward": 0.90,
        "question": "What is the noise level?",
        "answer": "Excessive noise in tile.",
    }

    # Example 3: Collapse (γ near-zero)
    collapsed_tile = {
        "_meta": {"gamma": 0.001, "H": 0.01, "V": 30, "role": "agent", "action": "write"},
        "reward": 0.75,
        "question": "System status?",
        "answer": "Reporting.",
    }

    # Example 4: Forged metadata (impossible V)
    forged_tile = {
        "_meta": {"gamma": 0.5, "H": 0.5, "V": -1, "role": "human", "action": "write"},
        "reward": 0.95,
        "question": "Fleet config?",
        "answer": "Configuration at V=-1.",
    }

    # Example 5: Low PRM reward (spurious entropy)
    noisy_tile = {
        "_meta": {"gamma": 0.8, "H": 1.0, "V": 20, "role": "agent", "action": "write"},
        "reward": 0.01,
        "question": "Random noise?",
        "answer": "No meaningful content.",
    }

    examples = [
        ("Good tile", good_tile),
        ("High entropy", high_entropy_tile),
        ("Collapsed agent", collapsed_tile),
        ("Forged metadata", forged_tile),
        ("Spurious noise", noisy_tile),
    ]

    print("=== GatePipeline Examples (σ=3.0) ===\n")
    for label, tile in examples:
        passed, reason, atype = pipeline.check_tile(tile)
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {label}: {status}")
        print(f"    reason: {reason}")
        if atype and atype != "NONE":
            print(f"    anomaly: {atype}")
        print()

    print(f"Stats: {json.dumps(pipeline.stats(), indent=2)}")
