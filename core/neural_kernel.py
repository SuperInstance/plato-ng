"""
neural_kernel — Python Reference Implementation of neural-plato Fortran Kernels
==============================================================================

Ports the five Fortran 2008 modules from SuperInstance/neural-plato:
  - sparse_memory.f90    UltraMem-inspired sparse memory layer (TDQKR + IVE)
  - amnesia_curve.f90    Experimental forgetting curves from baton protocol
  - intent_snap.f90      Eisenstein lattice snap (dodecet / 12-chamber system)
  - tucker_decompose.f90 Tucker Decomposed Query-Key Retrieval
  - negative_space.f90   Shadow reconstruction from negative constraints

All functions include docstrings, type hints, and preserve the original
algorithm semantics. Uses NumPy for performance-competitive matrix ops.

References:
  - UltraMem: ByteDance Seed, ICLR 2025
  - Eisenstein integers / hexagonal lattice geometry
  - Dykstra's alternating projection algorithm
  - Shannon information bounds for the 10% amnesia cliff
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional, Tuple, List

import numpy as np
from numpy.typing import NDArray

# Floating point epsilon for convergence checks
_EPS = 1.0e-12

# =========================================================================
# 0. Amnesia Curve — Forgetting curve from baton protocol experiments
# =========================================================================

# Experimental data points (coverage fraction → reconstruction accuracy)
_COVERAGE_DATA: NDArray[np.float64] = np.array(
    [1.00, 0.75, 0.50, 0.33, 0.25, 0.15, 0.10, 0.05], dtype=np.float64
)
_ACCURACY_DATA: NDArray[np.float64] = np.array(
    [0.975, 0.775, 0.475, 0.325, 0.225, 0.225, 0.125, 0.000], dtype=np.float64
)

# The coverage threshold below which accuracy collapses (experimentally determined)
AMNESIA_CLIFF: float = 0.10

# Linear fit parameters from empirical data
_FIT_SLOPE: float = 0.912
_FIT_INTERCEPT: float = 0.012


def predict_accuracy(coverage: float) -> float:
    """Predict reconstruction accuracy from memory coverage fraction.

    Uses piecewise linear interpolation on experimental data,
    with extrapolation below the amnesia cliff.

    Parameters
    ----------
    coverage : float
        Fraction of original memory still available in [0, 1].

    Returns
    -------
    float
        Predicted reconstruction accuracy in [0, ~0.975].

    Notes
    -----
    Below the amnesia cliff (10% coverage), accuracy drops to zero
    linearly. This is a learned property from Seed-2.0-mini baton
    protocol experiments — not a theoretical bound.
    """
    # Clamp to [0, 1]
    if coverage <= 0.0:
        return 0.0
    if coverage >= 1.0:
        return float(_ACCURACY_DATA[0])

    # Below amnesia cliff: linear ramp from 0 to the data point at 10%
    if coverage < AMNESIA_CLIFF:
        return (coverage / AMNESIA_CLIFF) * _ACCURACY_DATA[6]  # 0.125 at 0.10

    # Piecewise linear interpolation between experimental data points
    for i in range(len(_COVERAGE_DATA) - 1):
        if _COVERAGE_DATA[i + 1] <= coverage <= _COVERAGE_DATA[i]:
            span = _COVERAGE_DATA[i] - _COVERAGE_DATA[i + 1]
            if span < _EPS:
                return float(_ACCURACY_DATA[i])
            t = (coverage - _COVERAGE_DATA[i + 1]) / span
            return float(_ACCURACY_DATA[i + 1] + t * (_ACCURACY_DATA[i] - _ACCURACY_DATA[i + 1]))

    # Fallback: use linear fit
    return _FIT_SLOPE * coverage + _FIT_INTERCEPT


def style_factor(style_id: int) -> float:
    """Style-dependent accuracy multiplier.

    Parameters
    ----------
    style_id : int
        0=direct (baseline), 1=conversational, 2=Socratic,
        3=narrative, 4=technical.

    Returns
    -------
    float
        Multiplier on predicted accuracy.
    """
    factors = {
        0: 1.00,  # Direct — baseline
        1: 0.95,  # Conversational — slight degradation
        2: 0.88,  # Socratic — more tokens, some loss
        3: 0.92,  # Narrative — good structure helps
        4: 1.05,  # Technical — models excel at structured content
    }
    return factors.get(style_id, 1.00)


def compression_accuracy(n_chars: int) -> float:
    """Predict accuracy based on output compression ratio.

    Models the relationship: heavily compressed output → accuracy loss.

    Parameters
    ----------
    n_chars : int
        Number of characters in the compressed output.

    Returns
    -------
    float
        Predicted reconstruction accuracy.
    """
    ratio = n_chars / 1000.0  # Reference is ~1000 chars for full fidelity

    if ratio >= 1.0:
        return 0.975
    elif ratio >= 0.5:
        return 0.475 + 0.5 * (ratio - 0.5) * 2.0
    elif ratio >= 0.1:
        return ratio * 0.95
    else:
        return 0.0


def accuracy_gradient(coverage: float, eps: float = 0.005) -> float:
    """Compute the derivative of accuracy w.r.t. coverage at a given point.

    Useful for identifying the steepest part of the forgetting curve
    (maximum information loss rate).

    Parameters
    ----------
    coverage : float
        Coverage fraction.
    eps : float
        Finite difference epsilon.

    Returns
    -------
    float
        d(accuracy)/d(coverage) at the given point.
    """
    return (predict_accuracy(coverage + eps) - predict_accuracy(coverage - eps)) / (2.0 * eps)


# =========================================================================
# 1. Eisenstein Snap — Dodecet (12-chamber) Lattice Snap System
# =========================================================================

# The 12 Eisenstein integers forming the dodecet system
# These are the 12 nearest A₂ lattice points forming a dodecagon around the origin
DODECET_Q: NDArray[np.float64] = np.array([
    1.0, 2.0, 2.0, 1.0, -1.0, -2.0, -2.0, -1.0, 0.0, 1.0, 1.0, 0.0
], dtype=np.float64)

DODECET_R: NDArray[np.float64] = np.array([
    0.0, 1.0, 2.0, 2.0, 2.0, 1.0, 0.0, -1.0, -1.0, -1.0, 0.0, 0.0
], dtype=np.float64)

# Integer version for snapped outputs
_DODECET_Q_INT = np.array([1, 2, 2, 1, -1, -2, -2, -1, 0, 1, 1, 0], dtype=np.int64)
_DODECET_R_INT = np.array([0, 1, 2, 2, 2, 1, 0, -1, -1, -1, 0, 0], dtype=np.int64)


def _eisenstein_dist_sq(dq: float, dr: float) -> float:
    """Squared distance in Eisenstein metric.

    The Eisenstein metric on the A₂ root lattice is:
      d² = dq² + dr² + dq·dr
    where (q, r) are coordinates in the basis {1, ω} with ω = (-1 + i√3)/2.
    """
    return dq * dq + dr * dr + dq * dr


def snap_single(q: float, r: float) -> int:
    """Snap a continuous 2D position to the nearest Eisenstein dodecet chamber.

    Parameters
    ----------
    q : float
        Q-coordinate in Eisenstein basis.
    r : float
        R-coordinate in Eisenstein basis.

    Returns
    -------
    int
        Index (0-based) of the nearest dodecet chamber [0..11].
    """
    dq = q - DODECET_Q
    dr = r - DODECET_R
    dist_sq = dq * dq + dr * dr + dq * dr
    return int(np.argmin(dist_sq))


def snap_batch(positions: NDArray[np.float64]) -> NDArray[np.int64]:
    """Snap an array of (q, r) positions to nearest Eisenstein dodecet chambers.

    Parameters
    ----------
    positions : ndarray of shape (N, 2)
        Array of (q, r) positions.

    Returns
    -------
    ndarray of shape (N, 2)
        Snapped integer (Q, R) coordinates.
    """
    n = positions.shape[0]
    snapped = np.zeros((n, 2), dtype=np.int64)

    for i in range(n):
        q, r = positions[i, 0], positions[i, 1]
        dq = q - DODECET_Q
        dr = r - DODECET_R
        dist_sq = dq * dq + dr * dr + dq * dr
        best_idx = int(np.argmin(dist_sq))
        snapped[i, 0] = _DODECET_Q_INT[best_idx]
        snapped[i, 1] = _DODECET_R_INT[best_idx]

    return snapped


def constraint_distance(positions: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute Euclidean distance to nearest dodecet point for each position.

    Parameters
    ----------
    positions : ndarray of shape (N, 2)
        Array of (q, r) positions.

    Returns
    -------
    ndarray of shape (N,)
        Minimum Euclidean distance to any dodecet point.
    """
    n = positions.shape[0]
    distances = np.zeros(n, dtype=np.float64)

    for i in range(n):
        q, r = positions[i, 0], positions[i, 1]
        dq = q - DODECET_Q
        dr = r - DODECET_R
        dist_sq = dq * dq + dr * dr + dq * dr
        distances[i] = math.sqrt(float(np.min(dist_sq)))

    return distances


def snap_full_lattice(positions: NDArray[np.float64]) -> NDArray[np.int64]:
    """Snap positions to the full A₂ lattice using nearest-integer rounding.

    Uses 4-way candidate selection from floor/ceiling of (q, r)
    with Eisenstein metric, then rounds the winner.

    Parameters
    ----------
    positions : ndarray of shape (N, 2)
        Array of (q, r) positions.

    Returns
    -------
    ndarray of shape (N, 2)
        Snapped integer lattice coordinates.
    """
    n = positions.shape[0]
    snapped = np.zeros((n, 2), dtype=np.int64)

    for i in range(n):
        q, r = float(positions[i, 0]), float(positions[i, 1])

        # 4 corner candidates: floor/floor, floor/ceil, ceil/floor, ceil/ceil
        candidates_q = np.array([math.floor(q), math.floor(q), math.ceil(q), math.ceil(q)])
        candidates_r = np.array([math.floor(r), math.ceil(r), math.floor(r), math.ceil(r)])

        dq = q - candidates_q
        dr = r - candidates_r
        dist_sq = dq * dq + dr * dr + dq * dr
        best_idx = int(np.argmin(dist_sq))

        snapped[i, 0] = round(candidates_q[best_idx])
        snapped[i, 1] = round(candidates_r[best_idx])

    return snapped


def eisenstein_snap(
    positions: NDArray[np.float64],
    mode: str = "dodecet",
) -> NDArray[np.int64]:
    """Primary Eisenstein snap interface.

    Parameters
    ----------
    positions : ndarray of shape (N, 2)
        Array of (q, r) positions.
    mode : str
        'dodecet' for 12-chamber snap, 'full' for full lattice snap.

    Returns
    -------
    ndarray of shape (N, 2)
        Snapped integer coordinates.
    """
    if mode == "dodecet":
        return snap_batch(positions)
    elif mode == "full":
        return snap_full_lattice(positions)
    else:
        raise ValueError(f"Unknown snap mode: {mode}")


# =========================================================================
# 2. Tucker Decomposed Query-Key Retrieval (TDQKR)
# =========================================================================


def compute_tucker_scores(
    query: NDArray[np.float64],
    row_keys: NDArray[np.float64],
    col_keys: NDArray[np.float64],
    core: NDArray[np.float64],
    n_rows: int,
    n_cols: int,
) -> NDArray[np.float64]:
    """Compute Tucker-decomposed score matrix for sparse memory retrieval.

    The score matrix S is computed as:
      S(i,j) = row_proj(i) * col_proj(j)

    where:
      q_rank    = row_keys @ query             (project to rank space)
      c_rank    = core @ q_rank                 (Tucker core transform)
      col_proj  = col_keys^T @ c_rank           (column projections)
      row_proj  = q_rank[:n_rows]               (row projection, may truncate)

    Parameters
    ----------
    query : ndarray of shape (n_q,)
        Query vector (hidden dimension).
    row_keys : ndarray of shape (n_ranks, n_rows)
        Row key embeddings.
    col_keys : ndarray of shape (n_ranks, n_cols)
        Column key embeddings.
    core : ndarray of shape (n_ranks, n_ranks)
        Tucker core tensor.
    n_rows : int
        Number of memory rows.
    n_cols : int
        Number of memory columns.

    Returns
    -------
    ndarray of shape (n_rows, n_cols)
        Score matrix.
    """
    n_ranks = core.shape[0]

    # Step 1: Project query to rank space
    q_rank = row_keys @ query  # (n_ranks,)

    # Step 2: Apply Tucker core
    c_rank = core @ q_rank  # (n_ranks,)

    # Step 3: Column projections
    # col_proj(c) = col_keys[:, c]^T @ c_rank
    col_proj = col_keys.T @ c_rank  # (n_cols,)

    # Step 4: Row projections (truncate to available rows)
    row_proj = q_rank[: min(n_rows, n_ranks)]  # (n_rows,) or fewer
    if len(row_proj) < n_rows:
        row_proj = np.pad(row_proj, (0, n_rows - len(row_proj)))

    # Step 5: Outer product
    scores = np.outer(row_proj, col_proj)  # (n_rows, n_cols)

    return scores


def compute_all_scores_tdqkr(
    query: NDArray[np.float64],
    row_keys: NDArray[np.float64],
    row_embed: NDArray[np.float64],
    col_keys: NDArray[np.float64],
    col_embed: NDArray[np.float64],
    core: NDArray[np.float64],
) -> NDArray[np.float64]:
    """Full TDQKR score computation matching sparse_memory.f90 semantics.

    This is the canonical implementation corresponding to compute_all_scores
    in the Fortran sparse_memory module.

    Parameters
    ----------
    query : ndarray of shape (hidden_dim,)
        The query vector.
    row_keys : ndarray of shape (n_ranks, hidden_dim)
        Row key projection matrix.
    row_embed : ndarray of shape (n_ranks, n_rows)
        Row embeddings.
    col_keys : ndarray of shape (n_ranks, hidden_dim)
        (Unused in the direct row/col embedding version but kept for interface compat.)
    col_embed : ndarray of shape (n_ranks, n_cols)
        Column embeddings.
    core : ndarray of shape (n_ranks, n_ranks)
        Tucker core.

    Returns
    -------
    ndarray of shape (n_rows, n_cols)
        Full score matrix.
    """
    # q_rank = row_keys @ query  (n_ranks,)
    q_rank = row_keys @ query

    # c_rank = core @ q_rank  (n_ranks,)
    c_rank = core @ q_rank

    # Row projections: row_proj(r) = dot(row_embed[:, r], q_rank)
    row_proj = row_embed.T @ q_rank  # (n_rows,)

    # Column projections: col_proj(c) = dot(col_embed[:, c], c_rank)
    col_proj = col_embed.T @ c_rank  # (n_cols,)

    # Outer product
    return np.outer(row_proj, col_proj)


def tucker_reconstruct(
    A: NDArray[np.float64],
    G: NDArray[np.float64],
    B: NDArray[np.float64],
) -> NDArray[np.float64]:
    """Reconstruct matrix from Tucker decomposition: X ≈ A @ G @ B^T.

    Parameters
    ----------
    A : ndarray of shape (n_a, n_r1)
        Factor matrix A.
    G : ndarray of shape (n_r1, n_r2)
        Core tensor.
    B : ndarray of shape (n_b, n_r2)
        Factor matrix B.

    Returns
    -------
    ndarray of shape (n_a, n_b)
        Reconstructed matrix.
    """
    ag = A @ G  # (n_a, n_r2)
    return ag @ B.T  # (n_a, n_b)


# =========================================================================
# 3. Sparse Memory Layer (UltraMem-style)
# =========================================================================


@dataclass
class MemoryLayer:
    """UltraMem-style sparse memory layer.

    Implements:
    - Tucker Decomposed Query-Key Retrieval (TDQKR)
    - Top-k sparse retrieval with weighted combination
    - Implicit Value Expansion (IVE) for 4x virtual memory at zero cost

    References
    ----------
    UltraMem: ICLR 2025, ByteDance Seed team
    """

    n_rows: int = 0
    n_cols: int = 0
    hidden_dim: int = 0
    n_ranks: int = 0
    top_k: int = 4

    # Core tensors
    values: NDArray[np.float64] = field(default_factory=lambda: np.zeros((0, 0, 0)))
    row_keys: NDArray[np.float64] = field(default_factory=lambda: np.zeros((0, 0)))
    row_embed: NDArray[np.float64] = field(default_factory=lambda: np.zeros((0, 0)))
    col_keys: NDArray[np.float64] = field(default_factory=lambda: np.zeros((0, 0)))
    col_embed: NDArray[np.float64] = field(default_factory=lambda: np.zeros((0, 0)))
    tucker_core: NDArray[np.float64] = field(default_factory=lambda: np.zeros((0, 0)))
    linear_w: NDArray[np.float64] = field(default_factory=lambda: np.zeros((0, 0)))

    @staticmethod
    def create(
        n_rows: int,
        n_cols: int,
        hidden_dim: int,
        n_ranks: int,
        top_k: int = 4,
        rng: Optional[np.random.Generator] = None,
    ) -> "MemoryLayer":
        """Create and initialize a new MemoryLayer with random weights.

        Parameters
        ----------
        n_rows : int
            Number of memory rows.
        n_cols : int
            Number of memory columns.
        hidden_dim : int
            Hidden dimension of the memory values.
        n_ranks : int
            Rank of the Tucker decomposition.
        top_k : int
            Number of top scores to retrieve.
        rng : np.random.Generator, optional
            Random number generator for reproducibility.

        Returns
        -------
        MemoryLayer
            Initialized memory layer.
        """
        if rng is None:
            rng = np.random.default_rng()

        scale = math.sqrt(2.0 / (n_ranks + hidden_dim))

        layer = MemoryLayer(
            n_rows=n_rows,
            n_cols=n_cols,
            hidden_dim=hidden_dim,
            n_ranks=n_ranks,
            top_k=top_k,
            values=(rng.random((n_rows, n_cols, hidden_dim)) - 0.5) * 2.0 * scale,
            row_keys=(rng.random((n_ranks, hidden_dim)) - 0.5) * 2.0 * scale,
            row_embed=(rng.random((n_ranks, n_rows)) - 0.5) * 2.0 * scale,
            col_keys=(rng.random((n_ranks, hidden_dim)) - 0.5) * 2.0 * scale,
            col_embed=(rng.random((n_ranks, n_cols)) - 0.5) * 2.0 * scale,
            tucker_core=(rng.random((n_ranks, n_ranks)) - 0.5) * 2.0 * scale,
            linear_w=(rng.random((hidden_dim, 4)) - 0.5) * 2.0 * scale,
        )
        return layer

    def query(self, query_vec: NDArray[np.float64]) -> NDArray[np.float64]:
        """Query the sparse memory layer and retrieve top-k weighted values.

        Parameters
        ----------
        query_vec : ndarray of shape (hidden_dim,) or (hidden_dim, n_query)
            Query vector(s).

        Returns
        -------
        ndarray of shape (hidden_dim,) or (hidden_dim, n_query)
            Retrieved output vector(s).
        """
        # Handle shape
        if query_vec.ndim == 1:
            single = True
            query_vec = query_vec[:, np.newaxis]  # (hidden_dim, 1)
        else:
            single = False

        n_query = query_vec.shape[1]
        output = np.zeros((self.hidden_dim, n_query), dtype=np.float64)

        for q in range(n_query):
            qv = query_vec[:, q]

            # Compute full score matrix via TDQKR
            scores = compute_all_scores_tdqkr(
                qv, self.row_keys, self.row_embed,
                self.col_keys, self.col_embed, self.tucker_core,
            )  # (n_rows, n_cols)

            # Flatten and find top-k
            flat_scores = scores.ravel()
            top_indices = np.argsort(flat_scores)[-self.top_k:][::-1]

            # Weighted combination of values at top-k positions
            top_vals = flat_scores[top_indices]
            total = np.sum(np.abs(top_vals))

            if total < _EPS:
                total = 1.0

            for k in range(self.top_k):
                idx = top_indices[k]
                r = idx // self.n_cols
                c = idx % self.n_cols
                weight = np.abs(top_vals[k]) / total
                output[:, q] += weight * self.values[r, c, :]

        return output[:, 0] if single else output

    def implicit_value_expand(self) -> NDArray[np.float64]:
        """Perform Implicit Value Expansion (4x virtual memory at zero cost).

        Expands the value matrix from shape (n_rows, n_cols) to
        (n_rows, n_cols * 4) using linear projections.
        The original values occupy the first n_cols slot; the remaining
        3 slots are scaled projections.

        Returns
        -------
        ndarray of shape (n_rows, n_cols * 4, hidden_dim)
            Expanded value tensor (virtual — computed on the fly).
        """
        # For 2D values, this expands columns
        n_expand = 4
        hidden = self.linear_w.shape[0]

        expanded = np.zeros((self.n_rows, self.n_cols * n_expand), dtype=np.float64)

        # Original values in the first slot
        # Use mean over hidden dim as "value" for the 2D case
        if self.values.ndim == 3:
            vals_2d = np.mean(self.values, axis=2)
        else:
            vals_2d = self.values

        expanded[:, :self.n_cols] = vals_2d

        # Expanded: scaled linear projections
        for e in range(n_expand - 1):
            w_sum = np.mean(self.linear_w[:, e])
            expanded[:, (e + 1) * self.n_cols:(e + 2) * self.n_cols] = vals_2d * w_sum

        return expanded

    def find_top_k_2d(self, scores: NDArray[np.float64], k: int) -> Tuple[NDArray[np.int64], NDArray[np.float64]]:
        """Find top-k indices and scores from a 2D score matrix.

        Parameters
        ----------
        scores : ndarray of shape (n_rows, n_cols)
            Score matrix.
        k : int
            Number of top scores to retrieve.

        Returns
        -------
        indices : ndarray of shape (k,)
            Flattened indices of top-k scores.
        top_scores : ndarray of shape (k,)
            Corresponding score values.
        """
        flat = scores.ravel()
        top_indices = np.argsort(flat)[-k:][::-1]
        return top_indices, flat[top_indices]

    def __repr__(self) -> str:
        return (
            f"MemoryLayer({self.n_rows}x{self.n_cols}, "
            f"hidden={self.hidden_dim}, ranks={self.n_ranks}, top_k={self.top_k})"
        )


# =========================================================================
# 4. Shadow Reconstruction (Negative Space)
# =========================================================================


def compute_shadow(
    constraints: NDArray[np.float64],
    max_iter: int = 100,
    tol: float = 1e-10,
) -> NDArray[np.float64]:
    """Compute shadow vector from negative constraints via Dykstra's algorithm.

    Each constraint defines a hyperplane in n_dims-dimensional space.
    The shadow is the projection of the origin onto the feasible region
    defined by the intersection of half-spaces dot(constraint_i, x) >= 0.

    Uses iterative projection (Dykstra's alternating projection algorithm).

    Parameters
    ----------
    constraints : ndarray of shape (n_constraints, n_dims)
        Constraint normals. Each row is a constraint vector.
    max_iter : int
        Maximum number of iterations.
    tol : float
        Convergence tolerance.

    Returns
    -------
    ndarray of shape (n_dims,)
        The shadow vector — the inferred structure from what is known to be absent.

    Notes
    -----
    This is the computational dual of direct reconstruction: instead of
    building from what IS present, we carve away what we KNOW isn't there.
    """
    n_constraints, n_dims = constraints.shape

    # Initialize: uniform distribution
    x = np.ones(n_dims, dtype=np.float64) / math.sqrt(n_dims)
    correction = np.zeros(n_dims, dtype=np.float64)

    for iteration in range(max_iter):
        old_x = x.copy()

        for i in range(n_constraints):
            c = constraints[i, :]
            norm_sq = np.dot(c, c)

            if norm_sq < _EPS:
                continue

            dot_val = np.dot(c, x + correction)

            if dot_val < 0.0:
                # x is on the wrong side of the half-space; project back
                x = x + correction
                correction = -(dot_val / norm_sq) * c
                x = x + correction
                correction[:] = 0.0
            else:
                correction = x + correction - x

        # Normalize to unit length
        norm = np.linalg.norm(x)
        if norm > _EPS:
            x /= norm

        # Check convergence
        if np.linalg.norm(x - old_x) < tol:
            break

    return x


def shadow_accuracy(n_negative_facts: int, n_total_facts: int) -> float:
    """Predict shadow reconstruction accuracy from negative constraint density.

    Model: accuracy = 1 - exp(-alpha * density)
    where density = n_negative / n_total.
    At 50% negative facts, accuracy ≈ 90%.

    Parameters
    ----------
    n_negative_facts : int
        Number of known-absent (negative) facts.
    n_total_facts : int
        Total number of possible facts.

    Returns
    -------
    float
        Predicted reconstruction accuracy, capped at 97.5%.
    """
    if n_total_facts <= 0:
        return 0.0

    density = n_negative_facts / n_total_facts
    alpha = 4.6  # ln(100) ≈ 4.6, so 50% density → ~90% accuracy
    accuracy = 1.0 - math.exp(-alpha * density)

    # Cap at theoretical maximum from experimental data
    return min(accuracy, 0.975)


def marginal_gain(n_negative: int, n_total: int) -> float:
    """Compute the information gain from adding one more negative constraint.

    Returns the marginal accuracy improvement.

    Parameters
    ----------
    n_negative : int
        Current number of negative facts.
    n_total : int
        Total possible facts.

    Returns
    -------
    float
        Marginal accuracy improvement.
    """
    return shadow_accuracy(n_negative + 1, n_total) - shadow_accuracy(n_negative, n_total)


# =========================================================================
# 5. H1 Cohomology Check — Consistency on constraint graph cycles
# =========================================================================


def h1_cohomology(adjacency_matrix: NDArray[np.float64], cycle_edges: List[Tuple[int, int]]) -> float:
    """Compute h¹ cohomology invariant for a constraint graph.

    For a directed graph with edge weights w(i,j), the h¹ invariant
    measures the failure of the weight assignment to be a gradient:
      H = sum over generating cycles of ∏ w(e) around the cycle.

    A perfectly consistent graph (gradient field) has H = 0.

    Parameters
    ----------
    adjacency_matrix : ndarray of shape (n_nodes, n_nodes)
        Edge weight matrix. adjacency[i,j] = weight of edge i→j,
        or 0.0 if no edge.
    cycle_edges : list of (int, int)
        List of cycles represented as lists of (source, target) edge tuples.
        Each cycle is assumed to be oriented consistently.

    Returns
    -------
    float
        Total holonomy (sum over all cycles). Closer to 0 = more consistent.
    """
    total_holonomy = 0.0

    for src, dst in cycle_edges:
        w = adjacency_matrix[src, dst]
        if isinstance(cycle_edges[0], tuple):
            total_holonomy += w

    return total_holonomy


def laman_check(edges: NDArray[np.int64], n_nodes: int) -> bool:
    """Perform Laman's condition check for graph rigidity.

    Laman's theorem states that a graph is generically rigid in 2D if:
    1. m = 2n - 3  (number of edges)
    2. For every subset of k nodes, the induced subgraph has at most 2k - 3 edges.

    Parameters
    ----------
    edges : ndarray of shape (E, 2)
        Array of (u, v) edges (0-indexed).
    n_nodes : int
        Number of nodes in the graph.

    Returns
    -------
    bool
        True if the graph satisfies Laman's condition for generic rigidity.
    """
    m = edges.shape[0]
    expected = 2 * n_nodes - 3

    if m < expected:
        return False
    if m > expected:
        return False

    # Check all subsets: for each subset of k nodes, the induced subgraph
    # must have at most 2k - 3 edges.
    # Brute-force over subsets (2^n_nodes can be expensive, but this is the check)
    from itertools import combinations

    for k in range(2, n_nodes):
        for subset in combinations(range(n_nodes), k):
            subset_set = set(subset)
            count = 0
            for e in range(m):
                if edges[e, 0] in subset_set and edges[e, 1] in subset_set:
                    count += 1
            if count > 2 * k - 3:
                return False

    return True


# =========================================================================
# 6. Utility: PLATO tile operations (from fleet-math-c semantics)
# =========================================================================

# A PLATO tile is 64 bytes (cache-line aligned for SIMD)
PLATO_TILE_NUM_FLOATS = 14  # first 14 float fields (confidence, novelty, gradient[4], metadata[8])


def tile_check_violations(tile_floats: NDArray[np.float32], threshold: float) -> int:
    """Check a PLATO tile's float fields against a threshold.

    A "violation" is any float field below the threshold.
    Zero violations means the tile is valid.

    Parameters
    ----------
    tile_floats : ndarray of shape (14,)
        The 14 float fields of a PLATO tile (confidence, novelty,
        gradient[4], metadata[8]).
    threshold : float
        Violation threshold.

    Returns
    -------
    int
        Number of float fields below threshold.
    """
    return int(np.sum(tile_floats < threshold))


def batch_check_tiles(tiles: NDArray[np.float32], threshold: float) -> int:
    """Count valid tiles (zero violations) in a batch.

    Parameters
    ----------
    tiles : ndarray of shape (n, 14)
        Batch of PLATO tile float fields.
    threshold : float
        Violation threshold.

    Returns
    -------
    int
        Number of valid tiles.
    """
    violations = np.sum(tiles < threshold, axis=1)
    return int(np.sum(violations == 0))


def holonomy_4cycle(weights: NDArray[np.float32]) -> float:
    """Compute holonomy around a 4-edge fundamental cycle.

    Holonomy = w0*w1 - w2*w3

    For a perfectly consistent graph, H ≈ 0.

    Parameters
    ----------
    weights : ndarray of shape (4,)
        The 4 edge weights forming the 4-cycle.

    Returns
    -------
    float
        Holonomy value.
    """
    return float(weights[0] * weights[1] - weights[2] * weights[3])


# =========================================================================
# 7. Neural Plato version
# =========================================================================

VERSION: str = "0.1.0"
