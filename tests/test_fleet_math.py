"""Tests for plato-ng core fleet mathematics — H1 emergence, Laman rigidity, ZHC, fields."""
import pytest

from core.fleet_math import (
    ConstraintGraph,
    Field,
    betti_1,
    connected_components,
    detect_emergence,
    emergence_severity,
    is_minimally_rigid,
    is_rigid,
    rigid_margin,
)


class Graph:
    """Minimal networkx-like graph: .nodes and .edges."""

    def __init__(self, nodes, edges):
        self._nodes = list(nodes)
        self._edges = list(edges)

    @property
    def nodes(self):
        return self._nodes

    @property
    def edges(self):
        return self._edges


TREE = Graph([1, 2, 3, 4], [(1, 2), (2, 3), (3, 4)])
TRIANGLE = Graph([1, 2, 3], [(1, 2), (2, 3), (3, 1)])
K4 = Graph([1, 2, 3, 4], [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)])
TWO_COMPONENTS = Graph([1, 2, 3, 4], [(1, 2), (3, 4)])


# ---- H1 emergence ---------------------------------------------------------


def test_connected_components_of_a_tree():
    assert connected_components(TREE) == 1


def test_connected_components_of_disconnected_graph():
    assert connected_components(TWO_COMPONENTS) == 2


def test_connected_components_of_dict_adjacency():
    assert connected_components({1: [2], 2: [1], 3: [4], 4: [3]}) == 2


def test_betti_1_of_a_tree_is_zero():
    assert betti_1(TREE) == 0


def test_betti_1_of_a_triangle_is_one():
    assert betti_1(TRIANGLE) == 1


def test_betti_1_of_disconnected_graph():
    assert betti_1(TWO_COMPONENTS) == 0


def test_emergence_severity_of_k4():
    # beta1 = 3, V = 4 -> 3 / (4 - 2) - 1 = 0.5
    assert emergence_severity(K4) == pytest.approx(0.5)


def test_detect_emergence_on_k4():
    assert detect_emergence(K4) is True


def test_detect_emergence_on_a_tree():
    assert detect_emergence(TREE) is False


# ---- Laman rigidity --------------------------------------------------------


def test_is_rigid_on_a_triangle():
    assert is_rigid(TRIANGLE) is True


def test_is_rigid_on_a_path():
    # 3 edges for 4 nodes, but rigidity needs 2*4 - 3 = 5
    assert is_rigid(TREE) is False


def test_is_rigid_on_k4():
    assert is_rigid(K4) is True


def test_is_minimally_rigid_on_a_triangle():
    assert is_minimally_rigid(TRIANGLE) is True


def test_is_minimally_rigid_on_a_tree():
    assert is_minimally_rigid(TREE) is False


def test_is_minimally_rigid_requires_connectivity():
    assert is_minimally_rigid(TWO_COMPONENTS) is False


def test_rigid_margin_of_a_triangle_is_zero():
    assert rigid_margin(TRIANGLE) == 0


def test_rigid_margin_of_k4_is_one():
    assert rigid_margin(K4) == 1


def test_rigid_margin_of_a_path_is_negative():
    assert rigid_margin(TREE) == -2


# ---- constraint field ------------------------------------------------------


def test_field_read_on_empty_field():
    assert Field().read(0.0, 0.0) == 0.0


def test_field_exact_match_returns_weight():
    field = Field()
    field.embed("a", 1.0, 2.0, weight=0.75)
    assert field.read(1.0, 2.0) == 0.75


def test_field_interpolates_between_points():
    field = Field()
    field.embed("a", 0.0, 0.0, weight=1.0)
    field.embed("b", 2.0, 0.0, weight=0.0)
    value = field.read(1.0, 0.0)
    assert 0.0 < value < 1.0


def test_field_embed_updates_existing_position():
    field = Field()
    field.embed("a", 1.0, 1.0, weight=1.0)
    field.embed("a", 2.0, 2.0, weight=0.5)
    assert field.points["a"] == (2.0, 2.0, 0.5)


def test_field_remove():
    field = Field()
    field.embed("a", 1.0, 1.0)
    field.remove("a")
    assert field.points == {}


def test_field_gradients():
    field = Field()
    field.embed("a", 0.0, 0.0, weight=1.0)
    field.embed("b", 1.0, 0.0, weight=0.0)
    gradients = field.gradients(resolution=4)
    assert gradients
    assert {"x", "y", "gx", "gy", "magnitude"} <= set(gradients[0])


def test_field_gradients_on_empty_field():
    assert Field().gradients() == []


def test_field_gaps():
    field = Field()
    field.embed("a", 0.0, 0.0)
    field.embed("b", 0.1, 0.1)
    field.embed("c", 10.0, 10.0)
    gaps = field.gaps(grid_size=4, density_threshold=0.5)
    assert isinstance(gaps, list)


def test_field_gaps_on_empty_field():
    assert Field().gaps() == []


# ---- zero holonomy consensus -----------------------------------------------


def test_constraint_graph_add_edge_is_undirected():
    graph = ConstraintGraph()
    graph.add_edge("a", "b", 2.0)
    assert graph.weight("a", "b") == 2.0
    assert graph.weight("b", "a") == 2.0


def test_constraint_graph_rejects_non_positive_weight():
    graph = ConstraintGraph()
    with pytest.raises(ValueError, match="must be positive"):
        graph.add_edge("a", "b", 0.0)


def test_constraint_graph_nodes_and_edges():
    graph = ConstraintGraph()
    graph.add_edge("a", "b")
    graph.add_edge("b", "c")
    assert sorted(graph.nodes) == ["a", "b", "c"]
    assert len(graph.edges) == 2


def test_constraint_graph_spanning_tree():
    graph = ConstraintGraph()
    graph.add_edge("a", "b")
    graph.add_edge("b", "c")
    graph.add_edge("c", "a")
    assert len(graph.spanning_tree()) == 2


def test_constraint_graph_fundamental_cycles():
    graph = ConstraintGraph()
    graph.add_edge("a", "b")
    graph.add_edge("b", "c")
    graph.add_edge("c", "a")
    assert len(graph.fundamental_cycles()) == 1


def test_holonomy_of_a_consistent_triangle_is_one():
    graph = ConstraintGraph()
    graph.add_edge("a", "b", 1.0)
    graph.add_edge("b", "c", 1.0)
    graph.add_edge("c", "a", 1.0)
    consensus, violations = graph.check_consensus()
    assert consensus is True
    assert violations == []


def test_holonomy_violation_is_detected():
    graph = ConstraintGraph()
    graph.add_edge("a", "b", 1.0)
    graph.add_edge("b", "c", 1.0)
    graph.add_edge("c", "a", 2.0)
    consensus, violations = graph.check_consensus()
    assert consensus is False
    assert len(violations) == 1


def test_holonomy_of_empty_graph():
    graph = ConstraintGraph()
    assert graph.fundamental_cycles() == []
    assert graph.check_consensus() == (True, [])
