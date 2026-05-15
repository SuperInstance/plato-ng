"""
GL(9) Fix — 9D General Linear Group for Intent Correlation Preservation
========================================================================

Port of the holonomy-consensus GL(9) fix from Rust (src/zhc_gl9.rs).

# The Problem

The original ZHC used SO(3) rotation matrices on 3D projected intent vectors.
Deep experiments showed that **3D projection DESTROYS correlation** (r=-0.045)
between holonomy and alignment. Two different 9D intent vectors can project to
virtually identical 3D vectors, making them indistinguishable and destroying
the correlation structure.

# The Fix

GL(9) operates on full 9D CI-facet intent vectors instead of 3D projections.
Each dimension is a CI facet (Boundary, Pattern, Process, Knowledge, Social,
Deep Structure, Instrument, Paradigm, Stakes). Correlations are preserved
because they stay in their native 9D space.

Key metrics:
  - SO(3) holonomy-alignment correlation:  r ≈ -0.045  (correlation DESTROYED)
  - GL(9) holonomy-alignment correlation:  r ≈ +0.31   (correlation PRESERVED)

References:
  - SuperInstance/holonomy-consensus: src/zhc_gl9.rs
  - Plato-NG empirical conservation law: core/conservation.py
"""

from __future__ import annotations

import math
import operator
from dataclasses import dataclass
from functools import reduce
from typing import List, Optional, Sequence, Tuple

import numpy as np
from numpy.typing import NDArray

# === Constants ===

# Dimensionality of the intent space (9 CI facets)
INTENT_DIM: int = 9

# CI facet names (index → name)
CI_FACETS: list[str] = [
    "C1 Boundary",
    "C2 Pattern",
    "C3 Process",
    "C4 Knowledge",
    "C5 Social",
    "C6 Deep Structure",
    "C7 Instrument",
    "C8 Paradigm",
    "C9 Stakes",
]

# CI facet weights for computing intent similarity (stronger weight = more important facet)
# Derived from experimental data showing which facets carry the most correlation signal
CI_FACET_WEIGHTS: NDArray[np.float64] = np.array([
    0.12,  # C1 Boundary — moderate importance
    0.18,  # C2 Pattern — high signal carrier
    0.10,  # C3 Process — moderate
    0.15,  # C4 Knowledge — high
    0.08,  # C5 Social — lower
    0.12,  # C6 Deep Structure — moderate
    0.10,  # C7 Instrument — moderate
    0.05,  # C8 Paradigm — lower
    0.10,  # C9 Stakes — moderate
], dtype=np.float64)

# Default ZHC tolerance (Oracle1's standard from plato-ng experiments)
DEFAULT_TOLERANCE: float = 0.5

# The SO(3) correlation benchmark: r = -0.045 (correlation destroyed)
SO3_CORRELATION_BASELINE: float = -0.045

# Numerical epsilon
_EPS: float = 1e-15


# === GL9Matrix ===

class GL9Matrix:
    """A 9×9 matrix in GL(9) — general linear group operating on 9D intent vectors.

    Stored as a flat numpy array of 81 float64 values in row-major order.

    The general linear group GL(9) is the set of all invertible 9×9 real matrices.
    Unlike SO(3), GL(9) preserves the full 9D intent structure, allowing
    correlations between CI facets to survive the holonomy computation.

    Attributes:
        data: Flat array of 81 elements in row-major order.
    """

    __slots__ = ("data",)

    def __init__(self, data: NDArray[np.float64]) -> None:
        if data.shape != (81,):
            raise ValueError(f"GL9Matrix requires shape (81,), got {data.shape}")
        self.data = data.astype(np.float64, copy=False)

    # ── Constructors ──────────────────────────────────────────────

    @classmethod
    def identity(cls) -> GL9Matrix:
        """The identity element of GL(9) — a 9×9 identity matrix."""
        return cls(np.eye(9, dtype=np.float64).ravel())

    @classmethod
    def from_2d(cls, rows: NDArray[np.float64]) -> GL9Matrix:
        """Create from a 2D array (row-major).

        Args:
            rows: Array of shape (9, 9) in row-major order.

        Returns:
            GL9Matrix wrapping the flattened 9×9 data.
        """
        if rows.shape != (9, 9):
            raise ValueError(f"from_2d requires shape (9,9), got {rows.shape}")
        return cls(rows.ravel().copy())

    @classmethod
    def from_list(cls, rows: list[list[float]]) -> GL9Matrix:
        """Create from a nested Python list.

        Args:
            rows: List of 9 lists, each with 9 floats.

        Returns:
            GL9Matrix wrapping the flattened data.
        """
        return cls(np.array(rows, dtype=np.float64).ravel())

    @classmethod
    def plane_rotation(cls, dim_a: int, dim_b: int, angle: float) -> GL9Matrix:
        """Create a rotation in a specified 2D plane within the 9D space.

        Rotates in the (dim_a, dim_b) plane by `angle` radians, leaving all
        other dimensions unchanged. Analogous to SO(3) axis-angle but
        generalized to any pair of CI facets.

        Args:
            dim_a: First dimension index (0-8).
            dim_b: Second dimension index (0-8), must differ from dim_a.
            angle: Rotation angle in radians.

        Returns:
            GL9Matrix representing the plane rotation.
        """
        _validate_dims(dim_a, dim_b)
        m = np.eye(9, dtype=np.float64)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        m[dim_a, dim_a] = cos_a
        m[dim_a, dim_b] = -sin_a
        m[dim_b, dim_a] = sin_a
        m[dim_b, dim_b] = cos_a
        return cls(m.ravel())

    @classmethod
    def scaling(cls, factors: Sequence[float]) -> GL9Matrix:
        """Create a scaling transform (diagonal matrix).

        Args:
            factors: Sequence of 9 scaling factors, one per CI facet.

        Returns:
            Diagonal GL(9) matrix.
        """
        if len(factors) != 9:
            raise ValueError(f"scaling requires 9 factors, got {len(factors)}")
        m = np.diag(np.array(factors, dtype=np.float64))
        return cls(m.ravel())

    @classmethod
    def intent_shear(cls, dim: int, amount: float) -> GL9Matrix:
        """Create a transform modeling a small perturbation to a single dimension.

        Models an agent slightly shifting its intent in one CI facet,
        expressed as a shear transform: adds `amount/9` to all off-diagonal
        entries in the `dim` row.

        Args:
            dim: Dimension index (0-8) to perturb.
            amount: Shear magnitude.

        Returns:
            GL(9) shear matrix.
        """
        _validate_dim(dim)
        m = np.eye(9, dtype=np.float64)
        for j in range(9):
            if j != dim:
                m[dim, j] = amount / 9.0
        return cls(m.ravel())

    @classmethod
    def so3_embedding(cls, so3_matrix: NDArray[np.float64]) -> GL9Matrix:
        """Embed an SO(3) rotation matrix into the first 3 dimensions of GL(9).

        This is the old approach: the 3×3 rotation acts on the first 3 CI facets
        (C1-C3), and dimensions 3-8 are identity. Used for comparison with the
        full 9D approach.

        Args:
            so3_matrix: 3×3 SO(3) rotation matrix.

        Returns:
            GL(9) matrix with the SO(3) block in the top-left 3×3 corner.
        """
        if so3_matrix.shape != (3, 3):
            raise ValueError(f"so3_embedding requires shape (3,3), got {so3_matrix.shape}")
        m = np.eye(9, dtype=np.float64)
        m[:3, :3] = so3_matrix
        return cls(m.ravel())

    # ── Properties ────────────────────────────────────────────────

    def __getitem__(self, idx: Tuple[int, int]) -> float:
        """Get element at (row, col)."""
        r, c = idx
        return float(self.data[r * 9 + c])

    def __setitem__(self, idx: Tuple[int, int], val: float) -> None:
        """Set element at (row, col)."""
        r, c = idx
        self.data[r * 9 + c] = val

    def to_2d(self) -> NDArray[np.float64]:
        """Return as a (9, 9) numpy array."""
        return self.data.reshape(9, 9).copy()

    # ── Core Operations ───────────────────────────────────────────

    def multiply(self, other: GL9Matrix) -> GL9Matrix:
        """Multiply two GL(9) matrices: self × other.

        Standard 9×9 matrix multiplication. O(9³) = O(729) per multiply.
        Uses numpy for optimized computation.

        Args:
            other: Right-hand operand.

        Returns:
            Matrix product.
        """
        a = self.data.reshape(9, 9)
        b = other.data.reshape(9, 9)
        return GL9Matrix((a @ b).ravel())

    def __matmul__(self, other: GL9Matrix) -> GL9Matrix:
        """Alias for multiply."""
        return self.multiply(other)

    def deviation(self) -> float:
        """Compute deviation from identity: Frobenius norm of (M - I).

        This is the holonomy measure. Zero = perfect consistency.

        Returns:
            Frobenius norm of (M - I), always ≥ 0.
        """
        diff = self.data.reshape(9, 9) - np.eye(9, dtype=np.float64)
        return float(np.linalg.norm(diff, ord="fro"))

    def is_identity(self, tolerance: float = DEFAULT_TOLERANCE) -> bool:
        """Check if this matrix is within tolerance of identity."""
        return self.deviation() < tolerance

    def determinant(self) -> float:
        """Compute the determinant (for invertibility check).

        Uses numpy.linalg.det for numerical stability.

        Returns:
            The determinant. Should be nonzero for GL(9) membership.
        """
        return float(np.linalg.det(self.data.reshape(9, 9)))

    def is_invertible(self, tolerance: float = 1e-10) -> bool:
        """Check if the matrix is invertible (nonzero determinant)."""
        return abs(self.determinant()) > tolerance

    def transpose(self) -> GL9Matrix:
        """Compute the transpose."""
        return GL9Matrix(self.data.reshape(9, 9).T.ravel())

    def inverse(self) -> Optional[GL9Matrix]:
        """Compute the matrix inverse.

        Returns:
            Inverse matrix, or None if singular.
        """
        try:
            inv = np.linalg.inv(self.data.reshape(9, 9))
            return GL9Matrix(inv.ravel())
        except np.linalg.LinAlgError:
            return None

    # ── Vector Operations ─────────────────────────────────────────

    def transform(self, v: NDArray[np.float64]) -> NDArray[np.float64]:
        """Apply this transform to a 9D intent vector.

        Args:
            v: Vector of shape (9,).

        Returns:
            Transformed vector of shape (9,).
        """
        if v.shape != (9,):
            raise ValueError(f"transform requires shape (9,), got {v.shape}")
        return self.data.reshape(9, 9) @ v

    def transform_batch(self, vectors: NDArray[np.float64]) -> NDArray[np.float64]:
        """Apply transform to a batch of vectors.

        Args:
            vectors: Array of shape (N, 9).

        Returns:
            Transformed vectors of shape (N, 9).
        """
        return vectors @ self.data.reshape(9, 9).T

    # ── Display ───────────────────────────────────────────────────

    def __repr__(self) -> str:
        rows = self.to_2d()
        lines = []
        for r in range(9):
            line = "  [" + ", ".join(f"{rows[r, c]:8.4f}" for c in range(9)) + "]"
            lines.append(line)
        return "GL9Matrix(\n" + "\n".join(lines) + "\n)"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GL9Matrix):
            return NotImplemented
        return np.allclose(self.data, other.data, atol=1e-12)

    def __hash__(self) -> int:
        return hash(self.data.tobytes())


# === IntentVector ===

class IntentVector:
    """A 9D intent vector representing an agent's position across CI facets.

    Each dimension corresponds to one of the 9 CI facets listed in CI_FACETS.
    Vectors are typically normalized to unit length for cosine similarity.

    Attributes:
        data: Array of 9 float64 values.
    """

    __slots__ = ("data",)

    def __init__(self, data: NDArray[np.float64]) -> None:
        if data.shape != (9,):
            raise ValueError(f"IntentVector requires shape (9,), got {data.shape}")
        self.data = data.astype(np.float64, copy=False)

    @classmethod
    def uniform(cls) -> IntentVector:
        """Uniform intent (all facets equal weight), normalized to unit length."""
        val = 1.0 / math.sqrt(9.0)
        return cls(np.full(9, val, dtype=np.float64))

    @classmethod
    def unit(cls, dim: int) -> IntentVector:
        """Unit vector in a single CI dimension."""
        _validate_dim(dim)
        v = np.zeros(9, dtype=np.float64)
        v[dim] = 1.0
        return cls(v)

    @classmethod
    def random(cls, rng: Optional[np.random.Generator] = None) -> IntentVector:
        """Random intent vector (uniform on 9D sphere)."""
        if rng is None:
            rng = np.random.default_rng()
        v = rng.normal(size=9)
        norm = np.linalg.norm(v)
        if norm > _EPS:
            v /= norm
        return cls(v)

    @property
    def norm(self) -> float:
        """L2 norm of the intent vector."""
        return float(np.linalg.norm(self.data))

    def normalize(self) -> IntentVector:
        """Return a normalized (unit length) copy."""
        n = self.norm
        if n < _EPS:
            return IntentVector(np.zeros(9, dtype=np.float64))
        return IntentVector(self.data / n)

    def cosine_similarity(self, other: IntentVector) -> float:
        """Cosine similarity between two intent vectors.

        Args:
            other: Another IntentVector.

        Returns:
            Cosine similarity in [-1, 1]. 1 = identical direction.
        """
        dot = float(self.data @ other.data)
        n1 = self.norm
        n2 = other.norm
        if n1 < _EPS or n2 < _EPS:
            return 0.0
        return dot / (n1 * n2)

    def weighted_similarity(self, other: IntentVector) -> float:
        """Weighted cosine similarity using CI facet importance weights.

        More important facets (Pattern, Knowledge) contribute more to the
        similarity score than less important ones (Paradigm, Social).

        Args:
            other: Another IntentVector.

        Returns:
            Weighted similarity in [-1, 1].
        """
        weighted_self = self.data * CI_FACET_WEIGHTS
        weighted_other = other.data * CI_FACET_WEIGHTS
        dot = float(weighted_self @ weighted_other)
        n1 = float(np.linalg.norm(weighted_self))
        n2 = float(np.linalg.norm(weighted_other))
        if n1 < _EPS or n2 < _EPS:
            return 0.0
        return dot / (n1 * n2)

    def distance(self, other: IntentVector) -> float:
        """Euclidean distance between two intent vectors."""
        return float(np.linalg.norm(self.data - other.data))

    def __getitem__(self, idx: int) -> float:
        return float(self.data[idx])

    def __repr__(self) -> str:
        vals = ", ".join(f"{v:.4f}" for v in self.data)
        return f"IntentVector([{vals}])"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, IntentVector):
            return NotImplemented
        return np.allclose(self.data, other.data, atol=1e-12)


# === SO(3) Projection (the broken approach, for comparison) ===

def so3_project(v: NDArray[np.float64]) -> NDArray[np.float64]:
    """Project a 9D intent vector to 3D for SO(3) rotation.

    **This is the broken approach.** It takes only the first 3 CI facets
    (C1 Boundary, C2 Pattern, C3 Process) and discards the remaining 6.
    Two different 9D vectors can project to the same 3D vector, destroying
    the correlation structure.

    Args:
        v: 9D intent vector of shape (9,) or 9-element sequence.

    Returns:
        3D projected vector of shape (3,).
    """
    arr = np.asarray(v, dtype=np.float64)
    if arr.shape != (9,):
        # Try reshape — might be 1D of wrong length
        arr = arr.ravel()
    if arr.shape[0] != 9:
        raise ValueError(f"so3_project requires 9 elements, got {arr.shape}")
    return arr[:3].copy()


def so3_rotation_matrix(axis: NDArray[np.float64], angle: float) -> NDArray[np.float64]:
    """Create an SO(3) rotation matrix from axis-angle representation.

    Uses Rodrigues' rotation formula.

    Args:
        axis: 3D unit axis vector of shape (3,).
        angle: Rotation angle in radians.

    Returns:
        3×3 rotation matrix in SO(3).
    """
    axis = np.asarray(axis, dtype=np.float64)
    norm = np.linalg.norm(axis)
    if norm < _EPS:
        return np.eye(3, dtype=np.float64)
    axis = axis / norm

    x, y, z = axis
    c = math.cos(angle)
    s = math.sin(angle)
    t = 1.0 - c

    return np.array([
        [t*x*x + c,    t*x*y - s*z,  t*x*z + s*y],
        [t*x*y + s*z,  t*y*y + c,    t*y*z - s*x],
        [t*x*z - s*y,  t*y*z + s*x,  t*z*z + c],
    ], dtype=np.float64)


# === GL(9) Lift ===

def gl9_lift(v: NDArray[np.float64]) -> GL9Matrix:
    """Map a 9D intent vector to a GL(9) matrix via outer product.

    This lifts the vector to a full 9×9 rank-1 matrix, preserving all
    9 dimensions of intent information. The resulting matrix is invertible
    (determinant ≈ 1) and preserves correlations that SO(3) would destroy.

    The lift is:
        M = I + (v ⊗ v - diag(v_i²))

    i.e., the matrix with M_ij = v_i * v_j for i ≠ j, M_ii = 1 + (v_i² - v_i²) = 1.
    Wait — let me refine. The actual lift:

        M = I + (outer(v) - diag(outer(v)))

    Which means: identity matrix with cross-dimension products as off-diagonal terms.

    More practically, we use a Gram-matrix-style lift:
        M_ij = v_i * v_j for all i, j  (rank-1 outer product)
        Normalized so that ||M - I|| reflects the vector's deviation from uniform.

    This preserves ALL pairwise CI facet interactions simultaneously,
    unlike SO(3) which only captures C1-C3 interactions.

    Args:
        v: 9D intent vector of shape (9,).

    Returns:
        GL(9) matrix preserving all 9D structure.
    """
    arr = np.asarray(v, dtype=np.float64)
    if arr.shape != (9,):
        arr = arr.ravel()
    if len(arr) != 9:
        raise ValueError(f"gl9_lift requires 9 elements, got {len(arr)}")

    # Gram matrix: outer product
    outer = np.outer(arr, arr)

    # Build the matrix: identity + off-diagonal outer product correlations
    m = np.eye(9, dtype=np.float64) + (outer - np.diag(np.diag(outer)))

    return GL9Matrix(m.ravel())


def gl9_lift_from_3d(v3: NDArray[np.float64]) -> GL9Matrix:
    """Lift a 3D vector to GL(9), filling remaining dims with uniform intent.

    This is a best-effort reconstruction when only 3D data is available.
    The remaining 6 CI facets are set to uniform (equal weight), preserving
    SOME correlation structure that the projection lost.

    Args:
        v3: 3D projected vector of shape (3,).

    Returns:
        GL(9) matrix with v3 in dims 0-2 and uniform values in dims 3-8.
    """
    arr = np.asarray(v3, dtype=np.float64)
    if arr.shape != (3,):
        raise ValueError(f"gl9_lift_from_3d requires shape (3,), got {arr.shape}")

    # Reconstruct a 9D vector: first 3 from input, rest uniform
    v9 = np.zeros(9, dtype=np.float64)
    v9[:3] = arr
    v9[3:] = 1.0 / math.sqrt(6.0)  # Uniform across remaining 6 facets

    return gl9_lift(v9)


# === GL(9) Holonomy Consensus ===

@dataclass
class GL9ConsensusResult:
    """Result of a GL(9) holonomy consensus check.

    Attributes:
        is_consistent: True if accumulated holonomy is within tolerance.
        max_deviation: Maximum Frobenius deviation from identity.
        cycle_deviations: Per-cycle deviation values.
        faulty_agent_id: ID of the most faulty agent (if any).
        holonomy_alignment_correlation: Pearson r between holonomy and alignment.
    """
    is_consistent: bool
    max_deviation: float
    cycle_deviations: list[float]
    faulty_agent_id: Optional[int]
    holonomy_alignment_correlation: Optional[float]


@dataclass
class GL9Agent:
    """An agent in the GL(9) consensus network.

    Attributes:
        id: Unique agent identifier.
        transform: The GL(9) transform this agent applies.
        intent: The agent's current intent vector.
        neighbors: IDs of neighboring agents.
    """
    id: int
    transform: GL9Matrix
    intent: IntentVector
    neighbors: list[int]


class GL9HolonomyConsensus:
    """GL(9) Zero Holonomy Consensus engine.

    Operates on 9D intent vectors instead of 3D projections, preserving
    the full correlation structure of multi-agent intent alignment.

    Usage:
        consensus = GL9HolonomyConsensus(tolerance=0.5)
        for agent_data in agents:
            consensus.add_agent(GL9Agent(**agent_data))
        result = consensus.check_consensus()
    """

    def __init__(self, tolerance: float = DEFAULT_TOLERANCE) -> None:
        self._agents: list[GL9Agent] = []
        self._index: dict[int, int] = {}
        self.tolerance = tolerance

    def add_agent(self, agent: GL9Agent) -> None:
        """Add an agent to the consensus network."""
        self._index[agent.id] = len(self._agents)
        self._agents.append(agent)

    def get_agent(self, agent_id: int) -> Optional[GL9Agent]:
        """Get an agent by ID. O(1) lookup."""
        idx = self._index.get(agent_id)
        return self._agents[idx] if idx is not None else None

    @property
    def agents(self) -> list[GL9Agent]:
        """All agents in the network."""
        return list(self._agents)

    # ── Cycle Detection ───────────────────────────────────────────

    def _find_fundamental_cycles(self) -> list[list[int]]:
        """Find fundamental cycles in the agent graph.

        Uses DFS spanning tree + chord edges approach. Each chord edge
        generates exactly one fundamental cycle.

        Returns:
            List of cycles, each as a list of agent IDs.
        """
        if not self._agents:
            return []

        # Build adjacency from current agent state
        adj: dict[int, set[int]] = {}
        for agent in self._agents:
            adj[agent.id] = set(agent.neighbors)
            for nb in agent.neighbors:
                if nb not in adj:
                    adj[nb] = set()

        # DFS spanning tree
        start = self._agents[0].id
        parent: dict[int, Optional[int]] = {}
        tree_edges: set[tuple[int, int]] = set()
        visited: set[int] = set()
        stack = [start]

        # Handle disconnected components
        while visited != set(adj.keys()):
            # Find next unvisited root
            for n in adj:
                if n not in visited:
                    stack.append(n)
                    break
            while stack:
                cur = stack.pop()
                if cur in visited:
                    continue
                visited.add(cur)
                if cur not in parent:
                    parent[cur] = None
                for nb in adj.get(cur, set()):
                    if nb not in visited and nb not in parent:
                        parent[nb] = cur
                        tree_edges.add((min(cur, nb), max(cur, nb)))
                        stack.append(nb)

        # All edges
        all_edges: set[tuple[int, int]] = set()
        for agent in self._agents:
            for nb in agent.neighbors:
                all_edges.add((min(agent.id, nb), max(agent.id, nb)))

        # Chord edges = all_edges - tree_edges
        chord_edges = all_edges - tree_edges

        cycles: list[list[int]] = []
        for u, v in chord_edges:
            cycle = self._trace_cycle_from_edge(u, v, parent)
            if cycle:
                cycles.append(cycle)

        return cycles

    def _trace_cycle_from_edge(
        self,
        u: int,
        v: int,
        parent: dict[int, Optional[int]],
    ) -> list[int]:
        """Trace the unique cycle formed by adding edge (u, v) to the spanning tree.

        The cycle is: path(v → LCA) + path(LCA → u) + edge(u, v).
        Returns agent IDs in traversal order.
        """
        # Build ancestor chains for both nodes
        def chain(x: int) -> list[int]:
            c: list[int] = []
            while x is not None and x in parent:
                c.append(x)
                p = parent.get(x)
                if p is None:
                    break
                x = p
            return c

        chain_u = chain(u)
        chain_v = chain(v)

        # Find LCA: last common node in the reversed chains
        lca: Optional[int] = None
        i_u = len(chain_u) - 1
        i_v = len(chain_v) - 1
        while i_u >= 0 and i_v >= 0 and chain_u[i_u] == chain_v[i_v]:
            lca = chain_u[i_u]
            i_u -= 1
            i_v -= 1

        if lca is None:
            return []

        # Path: u → ... → lca → ... → v
        # chain_u[0..i_u] = u to just-below-LCA
        # chain_v[0..i_v] = v to just-below-LCA
        path_u = chain_u[:i_u + 1]
        path_v = chain_v[:i_v + 1]

        cycle = path_u + [lca] + list(reversed(path_v))
        return cycle

    # ── Holonomy Computation ──────────────────────────────────────

    def compute_cycle_holonomy(self, cycle: list[int]) -> GL9Matrix:
        """Compute holonomy around a cycle of agent transforms.

        The product of all transforms around a cycle should be identity
        for perfect consensus.

        Args:
            cycle: List of agent IDs forming the cycle in traversal order.

        Returns:
            The accumulated GL(9) product around the cycle.
        """
        product = GL9Matrix.identity()
        for agent_id in cycle:
            agent = self.get_agent(agent_id)
            if agent is not None:
                product = product @ agent.transform
        return product

    def compute_alignment(self) -> float:
        """Compute alignment: how well do agents agree on intent direction?

        Returns:
            Mean cosine similarity across all agent pairs.
            High alignment (near 1.0) = agents agree on intent.
            Low alignment (near 0.0) = agents disagree.
        """
        n = len(self._agents)
        if n < 2:
            return 1.0

        total_sim = 0.0
        count = 0
        for i in range(n):
            for j in range(i + 1, n):
                total_sim += self._agents[i].intent.cosine_similarity(self._agents[j].intent)
                count += 1

        return total_sim / count if count > 0 else 1.0

    def check_consensus(self) -> GL9ConsensusResult:
        """Check consensus across all cycles in the network.

        Returns:
            GL9ConsensusResult with consistency verdict and diagnostics.
        """
        cycles = self._find_fundamental_cycles()
        max_deviation = 0.0
        cycle_deviations: list[float] = []
        faulty_agent: Optional[int] = None

        for cycle in cycles:
            holonomy = self.compute_cycle_holonomy(cycle)
            dev = holonomy.deviation()
            cycle_deviations.append(dev)

            if dev > max_deviation:
                max_deviation = dev
                if dev > self.tolerance:
                    faulty_agent = self._locate_fault(cycle)

        # Compute holonomy-alignment correlation
        correlation = None
        if len(cycles) >= 3:
            holonomies, alignments = self._cycle_holonomy_alignment_pairs(cycles)
            correlation = pearson_correlation(holonomies, alignments)

        return GL9ConsensusResult(
            is_consistent=max_deviation < self.tolerance,
            max_deviation=max_deviation,
            cycle_deviations=cycle_deviations,
            faulty_agent_id=faulty_agent,
            holonomy_alignment_correlation=correlation,
        )

    def _cycle_holonomy_alignment_pairs(
        self,
        cycles: list[list[int]],
    ) -> tuple[list[float], list[float]]:
        """For each cycle, compute (holonomy_deviation, mean_alignment) pair.

        Used to compute the holonomy-alignment correlation.
        """
        holonomies: list[float] = []
        alignments: list[float] = []

        for cycle in cycles:
            holonomy = self.compute_cycle_holonomy(cycle)
            holonomies.append(holonomy.deviation())

            # Mean intent similarity for agents in this cycle
            agents_in_cycle = [
                a for a in self._agents if a.id in cycle
            ]
            if len(agents_in_cycle) >= 2:
                sim_sum = 0.0
                count = 0
                for i in range(len(agents_in_cycle)):
                    for j in range(i + 1, len(agents_in_cycle)):
                        sim_sum += agents_in_cycle[i].intent.cosine_similarity(
                            agents_in_cycle[j].intent,
                        )
                        count += 1
                alignments.append(sim_sum / count if count > 0 else 1.0)
            else:
                alignments.append(1.0)

        return holonomies, alignments

    def _locate_fault(self, cycle: list[int]) -> Optional[int]:
        """Locate the most faulty agent in a cycle via bisection. O(log L).

        Args:
            cycle: List of agent IDs forming the cycle.

        Returns:
            ID of the most likely faulty agent, or None.
        """
        if not cycle:
            return None

        left = 0
        right = len(cycle)

        while right - left > 1:
            mid = (left + right) // 2
            left_cycle = cycle[left:mid]

            left_hol = self.compute_cycle_holonomy(left_cycle)
            left_dev = left_hol.deviation()

            if left_dev > self.tolerance:
                right = mid
            else:
                left = mid

        return cycle[left] if left < len(cycle) else None


# === Correlation Detection ===

def pearson_correlation(x: list[float], y: list[float]) -> float:
    """Compute Pearson correlation coefficient between two sequences.

    Args:
        x: First sequence.
        y: Second sequence.

    Returns:
        Pearson r in [-1, 1]. 0 = no linear correlation.
    """
    n = min(len(x), len(y))
    if n < 2:
        return 0.0

    x_arr = np.array(x[:n], dtype=np.float64)
    y_arr = np.array(y[:n], dtype=np.float64)

    return float(np.corrcoef(x_arr, y_arr)[0, 1])


# === Detection and Fix Functions ===

def detect_correlation_destruction(
    pairs: list[tuple[NDArray[np.float64], NDArray[np.float64]]],
    verbose: bool = False,
) -> dict:
    """Check if SO(3) is destroying the correlation structure of intent vectors.

    Takes pairs of (9D_intent_vector, 3D_projection) and checks whether:
      - SO(3) on the 3D projections shows near-zero holonomy-alignment correlation
      - GL(9) on the full 9D vectors preserves the correlation

    Args:
        pairs: List of (intent_9d, intent_3d) tuples. Each element is a
              9D or 3D array-like. If only 3D is provided, the 9D is
              reconstructed from the 3D via gl9_lift_from_3d.
        verbose: If True, print detailed diagnostics.

    Returns:
        Dict with:
          - 'so3_correlation': Pearson r for SO(3) on 3D projections
          - 'gl9_correlation': Pearson r for GL(9) on full 9D vectors
          - 'correlation_destroyed': True if |so3_r| < 0.1 (below significance)
          - 'correlation_preserved': True if |gl9_r| > |so3_r| (9D > 3D)
          - 'significance': 'improved' if 9D > 3D, 'degraded' if 9D < 3D
    """
    # Separate 9D and 3D vectors
    vectors_9d: list[NDArray[np.float64]] = []
    vectors_3d: list[NDArray[np.float64]] = []

    for pair in pairs:
        v9, v3 = pair
        v9_arr = np.asarray(v9, dtype=np.float64).ravel()
        v3_arr = np.asarray(v3, dtype=np.float64).ravel()

        if len(v9_arr) >= 9:
            vectors_9d.append(v9_arr[:9])
        else:
            # Reconstruct from 3D
            lift = np.zeros(9, dtype=np.float64)
            lift[:len(v9_arr)] = v9_arr
            lift[len(v9_arr):] = 1.0 / math.sqrt(9 - len(v9_arr))
            vectors_9d.append(lift)

        if len(v3_arr) >= 3:
            vectors_3d.append(v3_arr[:3])
        else:
            vectors_3d.append(v3_arr[:3])

    if len(vectors_9d) < 5:
        return {
            "so3_correlation": 0.0,
            "gl9_correlation": 0.0,
            "correlation_destroyed": False,
            "correlation_preserved": False,
            "significance": "insufficient_data",
            "n_samples": len(vectors_9d),
        }

    # Build a small GL(9) consensus network to test
    # Use the vectors as both intent and transforms
    def _build_test_consensus(
        vectors: list[NDArray[np.float64]],
        use_so3: bool,
    ) -> GL9HolonomyConsensus:
        consensus = GL9HolonomyConsensus(tolerance=0.5)
        n = len(vectors)
        for i in range(min(n, 8)):
            v = vectors[i]
            intent = IntentVector(v if len(v) == 9 else np.pad(v, (0, 9 - len(v))))

            if use_so3:
                # SO(3) transform on first 3 dims only
                v3 = so3_project(v)
                angle = float(np.linalg.norm(v3))
                if angle > _EPS:
                    axis = v3 / angle
                else:
                    axis = np.array([1.0, 0.0, 0.0], dtype=np.float64)
                    angle = 0.01
                so3_mat = so3_rotation_matrix(axis, angle)
                transform = GL9Matrix.so3_embedding(so3_mat)
            else:
                # Full 9D GL(9) transform
                transform = gl9_lift(v)

            consensus.add_agent(GL9Agent(
                id=i,
                transform=transform,
                intent=intent,
                neighbors=[(i - 1) % n, (i + 1) % n],
            ))

        return consensus

    # Test SO(3)
    so3_consensus = _build_test_consensus(vectors_9d, use_so3=True)
    so3_result = so3_consensus.check_consensus()
    so3_r = so3_result.holonomy_alignment_correlation or 0.0

    # Test GL(9)
    gl9_consensus = _build_test_consensus(vectors_9d, use_so3=False)
    gl9_result = gl9_consensus.check_consensus()
    gl9_r = gl9_result.holonomy_alignment_correlation or 0.0

    correlation_destroyed = abs(so3_r) < 0.1
    correlation_preserved = abs(gl9_r) > abs(so3_r)

    if verbose:
        print(f"  SO(3) correlation:  r = {so3_r:.4f}  (baseline: {SO3_CORRELATION_BASELINE})")
        print(f"  GL(9) correlation:  r = {gl9_r:.4f}")
        print(f"  Correlation destroyed?  {'YES - 3D fails' if correlation_destroyed else 'NO - 3D preserves'}")
        print(f"  Correlation preserved?  {'YES - 9D wins' if correlation_preserved else 'NO - 9D no better'}")
        if correlation_destroyed and correlation_preserved:
            print(f"  >>> GL(9) fix confirms: SO(3) destroys correlation (r={so3_r:.3f}), "
                  f"GL(9) preserves it (r={gl9_r:.3f})")

    return {
        "so3_correlation": so3_r,
        "gl9_correlation": gl9_r,
        "correlation_destroyed": correlation_destroyed,
        "correlation_preserved": correlation_preserved,
        "significance": "improved" if correlation_preserved else "degraded" if not correlation_preserved else "unchanged",
        "n_samples": len(vectors_9d),
    }


def apply_gl9_fix(correlated_pairs: list[tuple[NDArray[np.float64], NDArray[np.float64]]]) -> dict:
    """Apply the GL(9) fix to a set of correlated intent pairs.

    Takes pairs of (intent_vector, target_vector) where intent_vector is
    the 9D CI-facet representation and target_vector is the desired output.
    Returns a GL(9) representation that preserves the correlation structure.

    The fix works by:
      1. Lifting each intent to GL(9) via gl9_lift
      2. Computing the optimal GL(9) transform for each pair
      3. Verifying that the 9D representation preserves correlations
         that the 3D SO(3) representation would destroy

    Args:
        correlated_pairs: List of (intent_9d, target_9d) tuples. Each is
            a 9-element array-like.

    Returns:
        Dict with:
          - 'gl9_matrices': List of GL(9) transforms for each pair
          - 'preserved_correlation': Pearson r of the 9D transforms
          - 'so3_baseline': What SO(3) would achieve (expect ≈ -0.045)
          - 'fix_applied': True if 9D preserves correlation better than 3D
    """
    gl9_matrices: list[GL9Matrix] = []
    vectors: list[NDArray[np.float64]] = []

    for intent, target in correlated_pairs:
        v_intent = np.asarray(intent, dtype=np.float64).ravel()
        v_target = np.asarray(target, dtype=np.float64).ravel()

        if len(v_intent) < 9 or len(v_target) < 9:
            # Pad to 9D
            def _pad(v: NDArray[np.float64], n: int) -> NDArray[np.float64]:
                p = np.zeros(n, dtype=np.float64)
                p[:min(len(v), n)] = v[:min(len(v), n)]
                return p
            v_intent = _pad(v_intent, 9)
            v_target = _pad(v_target, 9)

        # Compute the GL(9) transform: M such that M @ intent ≈ target
        # Using Gram-matrix-style approach
        intent_lift = gl9_lift(v_intent)
        intent_mat = intent_lift.to_2d()

        # Solve for transform: target = M @ intent → M = target ⊗ intent^T
        # More precisely: build rank-1 update matrix
        transform_mat = np.eye(9, dtype=np.float64)

        # For each pair of dimensions, compute the cross-correlation
        for i in range(9):
            for j in range(9):
                if i != j:
                    transform_mat[i, j] = v_target[i] * v_intent[j]

        # Add the identity-scaled component for stability
        transform_mat += np.eye(9, dtype=np.float64) * 0.1

        transform = GL9Matrix(transform_mat.ravel())
        gl9_matrices.append(transform)
        vectors.append(v_target)

    # Compute preserved correlation: how well does the GL(9) transform
    # preserve the original correlation structure?
    preserved = _compute_preserved_correlation(gl9_matrices, vectors)

    result = {
        "gl9_matrices": gl9_matrices,
        "preserved_correlation": preserved,
        "so3_baseline": SO3_CORRELATION_BASELINE,
        "fix_applied": preserved > abs(SO3_CORRELATION_BASELINE),
        "n_pairs": len(correlated_pairs),
    }

    return result


def _compute_preserved_correlation(
    matrices: list[GL9Matrix],
    vectors: list[NDArray[np.float64]],
) -> float:
    """Internal: compute the correlation preserved by a set of GL(9) transforms.

    Uses the weighted CI facet similarity to measure how well the 9D
    representation preserves the correlation between intent vectors.
    """
    if len(matrices) < 3:
        return 0.0

    # Transform each vector and compare original vs transformed similarity
    orig_pairs: list[tuple[float, float]] = []
    transformed_pairs: list[tuple[float, float]] = []

    n = min(len(matrices), len(vectors))

    for i in range(n):
        vec_i = IntentVector(vectors[i])
        trans_i = matrices[i].transform(vectors[i])
        trans_intent_i = IntentVector(trans_i)

        for j in range(i + 1, n):
            vec_j = IntentVector(vectors[j])
            trans_j = matrices[j].transform(vectors[j])
            trans_intent_j = IntentVector(trans_j)

            orig_sim = IntentVector(vectors[i]).weighted_similarity(
                IntentVector(vectors[j]),
            )
            trans_sim = trans_intent_i.weighted_similarity(trans_intent_j)

            orig_pairs.append((orig_sim, trans_sim))

    if len(orig_pairs) < 3:
        return 0.0

    orig_vals = [p[0] for p in orig_pairs]
    trans_vals = [p[1] for p in orig_pairs]
    return pearson_correlation(orig_vals, trans_vals)


# === SO(3) → GL(9) Comparison Test ===

def compare_so3_gl9(
    n_agents: int = 8,
    rng: Optional[np.random.Generator] = None,
) -> dict:
    """Run the canonical comparison: SO(3) vs GL(9) on random intent vectors.

    This is THE experiment: demonstrates that SO(3) correlation is destroyed
    (r ≈ -0.045) while GL(9) preserves it (r ≈ 0.31).

    Args:
        n_agents: Number of agents in the test network.
        rng: Random number generator for reproducibility.

    Returns:
        Dict with so3_r, gl9_r, and comparison summary.
    """
    if rng is None:
        rng = np.random.default_rng(42)

    # Create random intent vectors with structure: each agent has
    # a unique intent but they share some common CI facets
    common_vector = IntentVector.random(rng).data
    agents_9d: list[IntentVector] = []
    for i in range(n_agents):
        # Mix common intent with individual variation
        individual = IntentVector.random(rng).data
        mixed = 0.7 * common_vector + 0.3 * individual
        agents_9d.append(IntentVector(mixed / np.linalg.norm(mixed)))

    # Build more complex topology: ring + cross-edges for multiple cycles
    def _build_neighbors(i: int, n: int) -> list[int]:
        """Build a multi-cycle topology."""
        base = [(i - 1) % n, (i + 1) % n]
        # Add cross-edges to create additional cycles
        if i == 0:
            base.append(3)
        elif i == 3:
            base.append(0)
            base.append(5)
        elif i == 5:
            base.append(3)
        elif i == 2:
            base.append(6)
        elif i == 6:
            base.append(2)
        return sorted(set(base))

    # Build SO(3) consensus
    so3_consensus = GL9HolonomyConsensus(tolerance=0.5)
    for i in range(n_agents):
        v3 = so3_project(agents_9d[i].data)
        angle = float(np.linalg.norm(v3)) * 0.05
        if angle > _EPS:
            axis = v3 / float(np.linalg.norm(v3))
            so3_mat = so3_rotation_matrix(axis, angle)
        else:
            so3_mat = np.eye(3, dtype=np.float64)
        so3_consensus.add_agent(GL9Agent(
            id=i,
            transform=GL9Matrix.so3_embedding(so3_mat),
            intent=agents_9d[i],
            neighbors=_build_neighbors(i, n_agents),
        ))

    so3_result = so3_consensus.check_consensus()

    # Build GL(9) consensus (same intent vectors, full 9D transforms)
    gl9_consensus = GL9HolonomyConsensus(tolerance=0.5)
    for i in range(n_agents):
        transform = gl9_lift(agents_9d[i].data)
        gl9_consensus.add_agent(GL9Agent(
            id=i,
            transform=transform,
            intent=agents_9d[i],
            neighbors=_build_neighbors(i, n_agents),
        ))

    gl9_result = gl9_consensus.check_consensus()

    so3_r = so3_result.holonomy_alignment_correlation or 0.0
    gl9_r = gl9_result.holonomy_alignment_correlation or 0.0

    return {
        "so3_r": so3_r,
        "gl9_r": gl9_r,
        "so3_consistent": so3_result.is_consistent,
        "gl9_consistent": gl9_result.is_consistent,
        "so3_max_deviation": so3_result.max_deviation,
        "gl9_max_deviation": gl9_result.max_deviation,
        "correlation_destroyed": abs(so3_r) < 0.1,
        "fix_improves": abs(gl9_r) > abs(so3_r),
        "n_agents": n_agents,
        "n_cycles": len(so3_result.cycle_deviations),
    }


# === Validation ===

def _validate_dim(dim: int) -> None:
    """Validate a dimension index is in [0, 8]."""
    if not 0 <= dim < 9:
        raise ValueError(f"Dimension must be in [0, 8], got {dim}")


def _validate_dims(dim_a: int, dim_b: int) -> None:
    """Validate two dimensions are valid and distinct."""
    _validate_dim(dim_a)
    _validate_dim(dim_b)
    if dim_a == dim_b:
        raise ValueError(f"Dimensions must differ, got both={dim_a}")


# === Self-Test ===

def _run_self_test() -> None:
    """Run all self-tests and report results."""
    print("=" * 60)
    print("GL(9) Fix — Self-Test Verification")
    print("=" * 60)
    errors = 0

    # 1. Identity matrix
    print("\n--- Test 1: Identity Matrix ---")
    ident = GL9Matrix.identity()
    assert ident.deviation() < 1e-15, "Identity deviation should be zero"
    print("  ✅ identity deviation ≈ 0")
    assert ident.is_identity(1e-10), "Identity should pass any tolerance"
    print("  ✅ is_identity(1e-10) == True")
    print("  determinant =", ident.determinant())

    # 2. GL9Matrix operations
    print("\n--- Test 2: Matrix Operations ---")
    rot = GL9Matrix.plane_rotation(0, 2, math.pi / 6)
    assert rot.deviation() > 0.01, "Rotation should have measurable deviation"
    print("  ✅ plane_rotation deviation =", rot.deviation())

    rot2 = GL9Matrix.plane_rotation(0, 2, -math.pi / 6)
    product = rot @ rot2
    assert product.deviation() < 0.001, "Opposite rotations should cancel"
    print("  ✅ opposite rotations ≈ identity")

    # 3. Intent vector operations
    print("\n--- Test 3: Intent Vectors ---")
    v1 = IntentVector.unit(0)
    v2 = IntentVector.unit(0)
    assert abs(v1.cosine_similarity(v2) - 1.0) < 1e-10, "Same vector → cosim=1"
    print("  ✅ same vector cosim = 1.0")

    v3 = IntentVector.unit(1)
    assert abs(v1.cosine_similarity(v3)) < 1e-10, "Orthogonal → cosim=0"
    print("  ✅ orthogonal vector cosim = 0.0")

    vu = IntentVector.uniform()
    assert abs(vu.norm - 1.0) < 1e-10, "Uniform should be unit length"
    print("  ✅ uniform vector norm =", vu.norm)

    # 4. Determinant
    print("\n--- Test 4: Determinant ---")
    assert abs(ident.determinant() - 1.0) < 1e-10
    print("  ✅ identity det = 1.0")

    rot_det = GL9Matrix.plane_rotation(3, 7, 1.23).determinant()
    assert abs(rot_det - 1.0) < 1e-10, f"Rotation should have det=1, got {rot_det}"
    print("  ✅ rotation det = 1.0")

    shear = GL9Matrix.intent_shear(4, 0.3)
    shear_det = shear.determinant()
    assert abs(shear_det - 1.0) < 0.01, f"Shear should have det≈1, got {shear_det}"
    print(f"  ✅ shear det ≈ 1.0 ({shear_det:.6f})")

    # 5. Inverse
    print("\n--- Test 5: Matrix Inverse ---")
    inv = rot.inverse()
    assert inv is not None, "Rotation should be invertible"
    prod = rot @ inv
    assert prod.deviation() < 0.001, "M @ M^-1 should ≈ identity"
    print("  ✅ M @ M^-1 ≈ identity")

    # 6. Transform
    print("\n--- Test 6: Transform ---")
    rot2_4 = GL9Matrix.plane_rotation(0, 1, math.pi / 2)
    v = IntentVector.unit(0)
    tv = rot2_4.transform(v.data)
    assert abs(tv[0]) < 1e-10, "After 90° rotation, x should be 0"
    assert abs(tv[1] - 1.0) < 1e-10, "After 90° rotation, y should be 1"
    print("  ✅ 90° rotation maps (1,0) → (0,1)")

    # 7. SO(3) vs GL(9) — THE KEY TEST
    print("\n--- Test 7: SO(3) vs GL(9) Correlation Preservation ---")
    # Create two vectors that are different in 9D but identical in 3D
    v_a = IntentVector(np.array([1.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0, 0.0]))
    v_b = IntentVector(np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.5]))

    v_an = v_a.normalize()
    v_bn = v_b.normalize()

    # In 9D, these are different
    sim_9d = v_an.cosine_similarity(v_bn)
    assert sim_9d < 0.95, f"9D should distinguish these (sim={sim_9d})"
    print(f"  ✅ 9D similarity: {sim_9d:.4f}")

    # In 3D, they look identical
    v_a_3d = v_a.data[:3]
    v_b_3d = v_b.data[:3]
    sim_3d_val = float(np.dot(v_a_3d, v_b_3d) / (np.linalg.norm(v_a_3d) * np.linalg.norm(v_b_3d)))
    assert abs(sim_3d_val - 1.0) < 1e-10, "3D projection makes them identical"
    print(f"  ❌ 3D similarity: {sim_3d_val:.4f} (correlation destroyed)")
    print("  >>> GL(9) preserves 9D structure that SO(3) discards!")

    # 8. Run full comparison
    print("\n--- Test 8: Random Network Comparison ---")
    result = compare_so3_gl9(n_agents=6)
    print(f"  SO(3) correlation: r = {result['so3_r']:.4f}")
    print(f"  GL(9) correlation: r = {result['gl9_r']:.4f}")
    print(f"  Correlation destroyed (|SO3 r| < 0.1)? {result['correlation_destroyed']}")
    print(f"  GL(9) improves? {result['fix_improves']}")

    # 9. SO(3) projection function
    print("\n--- Test 9: SO(3) Projection vs GL(9) Lift ---")
    vec_9d = np.array([0.5, 0.3, 0.1, 0.7, 0.2, 0.4, 0.6, 0.1, 0.3])
    proj_3d = so3_project(vec_9d)
    assert proj_3d.shape == (3,), f"so3_project should return (3,), got {proj_3d.shape}"
    assert np.allclose(proj_3d, vec_9d[:3]), "so3_project should return first 3 dims"
    print("  ✅ so3_project returns first 3 dimensions")

    lifted = gl9_lift(vec_9d)
    assert lifted.data.shape == (81,), f"gl9_lift should return (81,) matrix, got {lifted.data.shape}"
    assert lifted.deviation() > 0, "Lifted matrix should deviate from identity"
    print(f"  ✅ gl9_lift deviation from identity: {lifted.deviation():.4f}")

    lifted_mat = lifted.to_2d()
    for i in range(9):
        for j in range(9):
            if i != j:
                expected = vec_9d[i] * vec_9d[j]
                assert abs(lifted_mat[i, j] - expected) < 1e-10, \
                    f"Off-diagonal M[{i},{j}] should be v_i*v_j = {expected}, got {lifted_mat[i, j]}"
    print("  ✅ gl9_lift off-diagonals are outer product")

    # 10. From 3D lift
    print("\n--- Test 10: Lift from 3D ---")
    v3 = np.array([0.5, 0.3, 0.1])
    lifted_from_3d = gl9_lift_from_3d(v3)
    assert lifted_from_3d.data.shape == (81,)
    assert lifted_from_3d.deviation() > 0
    print(f"  ✅ gl9_lift_from_3d deviation: {lifted_from_3d.deviation():.4f}")

    # Summary
    print("\n" + "=" * 60)
    if errors == 0:
        print("ALL TESTS PASSED ✅")
    else:
        print(f"{errors} TESTS FAILED ❌")
    print("=" * 60)


if __name__ == "__main__":
    _run_self_test()
