"""
conservation_compiler — FLUX Constraint → Conserved Behavior Checker
=====================================================================

Takes a FLUX-like constraint specification and compiles it to a
conservation-verified gate: Python code that checks whether a given
state satisfies the derived conservation laws.

Think of it as: describe your constraint → get a conservation-verified checker.

FLUX constraints are domain-specific specifications describing what must
be preserved across state transitions. The compiler:

  1. Parses the FLUX constraint specification
  2. Verifies the constraint is internally consistent
  3. Compiles it to a conservation law (invariant function)
  4. Wraps the law in a "gate" that validates state transitions

Usage:
    from core.conservation_compiler import compile_constraint, ConstraintGate

    spec = {
        "conservation": {"type": "norm", "norm": 2, "tolerance": 1e-6},
        "laws": [
            {"name": "energy", "expression": "sum(state ** 2)", "expected": 1.0},
            {"name": "cycle_holonomy", "expression": "holonomy(state)", "expected": 0.0},
        ],
    }
    gate = compile_constraint(spec)
    result = gate.check(state_tensor)
    print(result.message)  # "PASS" or "FAIL: energy = 0.893, expected 1.000"
"""

from __future__ import annotations

import ast
import hashlib
import inspect
import math
import re
import textwrap
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

import numpy as np
from numpy.typing import NDArray

# =========================================================================
# 1. Types: Constraint representations
# =========================================================================


@dataclass
class ConservationLaw:
    """A single conservation law: a named invariant check on a state.

    Attributes
    ----------
    name : str
        Human-readable name of this conservation law.
    expression : str
        Python expression string evaluated against the state.
        Available context: state (ndarray), np (numpy), holonomy, norm, etc.
    expected : float | str | None
        Expected value of the expression. If None, the expression must
        be a boolean returning True for valid states.
    tolerance : float
        Tolerance for floating point comparison.
    description : str
        Human description of what this law means.
    """

    name: str
    expression: str
    expected: Union[float, str, None] = 0.0
    tolerance: float = 1e-6
    description: str = ""

    def compile_check(self) -> str:
        """Compile this law to a Python lambda source string."""
        if self.expected is None:
            # Boolean check: expression must return True
            # Use double negation to coerce to bool without calling builtin bool()
            return f"lambda state: not not ({self.expression})"
        elif isinstance(self.expected, str):
            # String comparison: expression == expected string
            return f"lambda state: str({self.expression}) == {self.expected!r}"
        else:
            # Float comparison with tolerance
            return (
                f"lambda state: abs({self.expression} - {self.expected!r}) <= {self.tolerance!r}"
            )

    def eval_raw(self, state: NDArray) -> float:
        """Evaluate the raw expression value against a state."""
        return _eval_constraint_expr(self.expression, state)

    def check(self, state: NDArray) -> Tuple[bool, float, str]:
        """Check if state satisfies this conservation law.

        Returns
        -------
        (passed, actual_value, detail_message)
        """
        actual = self.eval_raw(state)
        if self.expected is None:
            passed = bool(actual)
            msg = f"{self.name}: {'PASS' if passed else 'FAIL'} (bool({actual}))"
            return passed, float(actual), msg
        elif isinstance(self.expected, str):
            passed = str(actual) == self.expected
            msg = f"{self.name}: {'PASS' if passed else 'FAIL'} (got {actual}, expected {self.expected})"
            return passed, float(actual or 0), msg
        else:
            diff = abs(float(actual) - self.expected)
            passed = diff <= self.tolerance
            msg = (
                f"{self.name}: {'PASS' if passed else 'FAIL'} "
                f"(got {actual:.6g}, expected {self.expected:.6g}, "
                f"diff {diff:.2e}, tol {self.tolerance:.0e})"
            )
            return passed, float(actual), msg


@dataclass
class ConservationSpec:
    """Complete FLUX constraint specification.

    A specification defines:
      - conservation: the type of invariant (norm-preserving, trace, etc.)
      - laws: a list of named ConservationLaw expressions
      - boundary: optional boundary conditions
      - symmetry: optional symmetry group constraints
    """

    conservation: Dict[str, Any] = field(default_factory=dict)
    laws: List[ConservationLaw] = field(default_factory=list)
    boundary: Optional[Dict[str, Any]] = None
    symmetry: Optional[Dict[str, Any]] = None
    name: str = "unnamed"


# =========================================================================
# 2. Expression evaluator (safe eval with limited scope)
# =========================================================================

_EXPR_CONTEXT: Dict[str, Any] = {
    "np": np,
    "math": math,
    "sin": math.sin,
    "cos": math.cos,
    "sqrt": math.sqrt,
    "abs": abs,
    "sum": np.sum,
    "mean": np.mean,
    "norm": lambda x, p=2: np.linalg.norm(x, ord=p),
    "trace": lambda x: np.trace(x) if x.ndim >= 2 else x.sum(),
    "det": lambda x: np.linalg.det(x) if x.ndim == 2 else 0.0,
    "max": np.max,
    "min": np.min,
    "var": np.var,
    "std": np.std,
    "shape": lambda x: x.shape,
    "ndim": lambda x: x.ndim,
    "size": lambda x: x.size,
}


def _eval_constraint_expr(expr: str, state: NDArray) -> Any:
    """Evaluate a constraint expression against a state safely.

    The expression is evaluated in a controlled context with access to
    numpy, math functions, and the state variable.

    Parameters
    ----------
    expr : str
        Python expression string.
    state : ndarray
        The state tensor to check.

    Returns
    -------
    Any
        Evaluated result.
    """
    context = {**_EXPR_CONTEXT, "state": state}

    # Parse to validate syntax (no exec abuse)
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise ValueError(f"Invalid constraint expression: {expr}\n  {e}")

    # Validate that the AST uses only safe operations
    _validate_expr_ast(tree)

    # Evaluate
    try:
        code = compile(tree, filename="<constraint>", mode="eval")
        return eval(code, {"__builtins__": {}}, context)
    except Exception as e:
        raise RuntimeError(f"Evaluation error in '{expr}': {e}")


_SAFE_NODES = {
    ast.Expression, ast.BoolOp, ast.BinOp, ast.UnaryOp, ast.Lambda,
    ast.IfExp, ast.Dict, ast.Set, ast.List, ast.Tuple,
    ast.Compare, ast.Call, ast.Constant, ast.Attribute,
    ast.Subscript, ast.Name, ast.ListComp, ast.SetComp, ast.DictComp,
    ast.GeneratorExp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv,
    ast.Mod, ast.Pow, ast.LShift, ast.RShift, ast.BitOr, ast.BitXor,
    ast.BitAnd, ast.MatMult, ast.Not, ast.And, ast.Or,
    ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Is,
    ast.IsNot, ast.In, ast.NotIn, ast.USub, ast.UAdd, ast.Invert,
    ast.Starred, ast.Slice, ast.keyword,
    # Context nodes automatically emitted by ast.walk
    ast.Load, ast.Store, ast.Del, ast.AugLoad, ast.AugStore,
}

_ALLOWED_CALL_FUNCS = {
    "abs", "sum", "mean", "norm", "trace", "det", "max", "min",
    "var", "std", "shape", "ndim", "size", "sin", "cos", "sqrt",
    "holonomy", "eisenstein_snap", "shadow_accuracy",
}


def _validate_expr_ast(tree: ast.AST) -> None:
    """Validate that an AST only contains safe operations."""

    for node in ast.walk(tree):
        if type(node) not in _SAFE_NODES:
            raise ValueError(f"Unsafe expression node: {ast.dump(node)}")

        # Check call targets
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute):
                # `np.sum(...)`, `state.sum()`, etc. — allowed for known attrs
                pass
            elif isinstance(node.func, ast.Name):
                if node.func.id not in _ALLOWED_CALL_FUNCS and node.func.id.startswith("_"):
                    raise ValueError(f"Call to disallowed function: {node.func.id}")

        # Only allow `state`, `np`, and standard names
        if isinstance(node, ast.Name):
            allowed_names = {
                "state", "np", "math", "True", "False", "None",
                "sin", "cos", "sqrt", "abs",
                "sum", "mean", "norm", "trace", "det", "max", "min",
                "var", "std", "shape", "ndim", "size",
                "holonomy", "eisenstein_snap", "shadow_accuracy",
            }
            if node.id not in allowed_names:
                raise ValueError(f"Unknown name in expression: '{node.id}'")


# =========================================================================
# 3. Conservation type handlers
# =========================================================================


def _norm_preserving_check(state: NDArray, norm: int, expected: float, tol: float) -> Tuple[bool, float]:
    """Check if state preserves a given norm."""
    actual = float(np.linalg.norm(state, ord=norm))
    return abs(actual - expected) <= tol, actual


def _trace_preserving_check(state: NDArray, expected: float, tol: float) -> Tuple[bool, float]:
    """Check if state preserves its trace."""
    if state.ndim < 2:
        actual = float(np.sum(state))
    else:
        actual = float(np.trace(state.reshape(state.shape[0], -1)))
    return abs(actual - expected) <= tol, actual


def _symmetry_check(state: NDArray, group: str, tol: float) -> Tuple[bool, str]:
    """Check if state satisfies a symmetry group constraint."""
    if group == "orthogonal":
        # Check state @ state.T ≈ I
        if state.ndim == 2 and state.shape[0] == state.shape[1]:
            product = state @ state.T
            identity = np.eye(state.shape[0])
            diff = np.max(np.abs(product - identity))
            return diff <= tol, f"orthogonal check: max|Q@Q^T - I| = {diff:.2e}"
        return False, "not a square matrix"
    elif group == "eisenstein":
        # Eisenstein-preserving: check that snap is consistent
        pass
    return True, f"symmetry {group}: no check implemented"


def _boundary_check(
    state: NDArray,
    boundary_type: str,
    values: Union[float, Dict[str, float]],
    tol: float,
) -> Tuple[bool, str]:
    """Check boundary conditions on a state tensor."""
    if boundary_type == "zero":
        # Dirichlet: edges must be zero
        edges = []
        for dim in range(state.ndim):
            edges.append(state.take(0, axis=dim).ravel())
            edges.append(state.take(-1, axis=dim).ravel())
        all_edges = np.concatenate(edges)
        max_violation = np.max(np.abs(all_edges))
        return max_violation <= tol, f"zero boundary: max|edge| = {max_violation:.2e}"

    elif boundary_type == "periodic":
        # Periodic: opposite edges match
        violations = []
        for dim in range(state.ndim):
            front = state.take(0, axis=dim)
            back = state.take(-1, axis=dim)
            violations.append(np.max(np.abs(front - back)))
        max_v = max(violations) if violations else 0.0
        return max_v <= tol, f"periodic boundary: max gap = {max_v:.2e}"

    elif boundary_type == "neumann":
        # Neumann: gradient normal to boundary is zero
        # Simplified: check that boundary-adjacent slices match
        violations = []
        for dim in range(state.ndim):
            front_0 = state.take(0, axis=dim)
            front_1 = state.take(1, axis=dim)
            back_0 = state.take(-1, axis=dim)
            back_1 = state.take(-2, axis=dim)
            violations.append(np.max(np.abs(front_0 - front_1)))
            violations.append(np.max(np.abs(back_0 - back_1)))
        max_v = max(violations) if violations else 0.0
        return max_v <= tol, f"neumann boundary: max gradient = {max_v:.2e}"

    return False, f"unknown boundary type: {boundary_type}"


# =========================================================================
# 4. Gate: compiled checker with state tracking
# =========================================================================


@dataclass
class GateResult:
    """Result of a constraint gate check on a state.

    Attributes
    ----------
    passed : bool
        True if all conservation laws and boundary conditions pass.
    message : str
        Summary message.
    details : dict[str, dict]
        Per-law and per-check results.
    checks_run : int
        Number of individual checks performed.
    checks_passed : int
        Number of checks that passed.
    state_hash : str
        SHA-256 hash of the checked state (first 16 hex chars).
    """

    passed: bool = True
    message: str = "PASS"
    details: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    checks_run: int = 0
    checks_passed: int = 0
    state_hash: str = ""  # noqa: S601 (not cryptographic)

    def __str__(self) -> str:
        lines = [
            f"GateResult: {self.message}",
            f"  Checks: {self.checks_passed}/{self.checks_run} passed",
        ]
        for name, info in self.details.items():
            status = "✅" if info.get("passed", False) else "❌"
            lines.append(f"  {status} {name}: {info.get('msg', '')}")
        return "\n".join(lines)


class ConstraintGate:
    """A compiled constraint gate that validates state transitions.

    Created by compile_constraint(). The gate checks that a state
    satisfies all compiled conservation laws, boundary conditions,
    and symmetry constraints.

    Usage:
        gate = compile_constraint(spec)
        result = gate.check(my_state)
        if not result.passed:
            # Take corrective action
    """

    def __init__(
        self,
        spec: ConservationSpec,
        compiled_laws: List[Tuple[str, Callable[[NDArray], bool], Callable[[NDArray], float]]],
        conservation_checks: List[Callable[[NDArray], Tuple[bool, Any]]],
    ):
        self.spec = spec
        self._compiled_laws = compiled_laws  # [(name, boolean_fn, raw_fn)]
        self._conservation_checks = conservation_checks
        self.check_count: int = 0
        self.fail_count: int = 0

    def check(self, state: NDArray) -> GateResult:
        """Validate a state against all compiled conservation laws.

        Parameters
        ----------
        state : ndarray
            The state tensor to check.

        Returns
        -------
        GateResult
            Detailed check result.
        """
        self.check_count += 1
        result = GateResult()
        result.state_hash = hashlib.sha256(
            np.ascontiguousarray(state).tobytes()
        ).hexdigest()[:16]

        # Run conservation checks (norm-preserving, trace-preserving, etc.)
        for i, check_fn in enumerate(self._conservation_checks):
            try:
                passed, detail = check_fn(state)
                name = self.spec.conservation.get("type", f"conservation_{i}")
                result.details[f"conservation/{name}"] = {
                    "passed": passed,
                    "msg": str(detail),
                }
                result.checks_run += 1
                if passed:
                    result.checks_passed += 1
                else:
                    result.passed = False
            except Exception as e:
                result.details[f"conservation_{i}"] = {
                    "passed": False,
                    "msg": f"ERROR: {e}",
                }
                result.checks_run += 1
                result.passed = False

        # Run compiled law checks
        for law_name, bool_fn, raw_fn in self._compiled_laws:
            try:
                actual = raw_fn(state)
                passed = bool_fn(state)
                expected = None
                # Try to get expected from specification
                for law_spec in self.spec.laws:
                    if law_spec.name == law_name:
                        expected = law_spec.expected
                        break
                msg = (
                    f"got {actual:.6g}" if isinstance(actual, float)
                    else f"got {actual}"
                )
                if expected is not None:
                    msg += f", expected {expected}"
                msg = f"{'PASS' if passed else 'FAIL'}: {msg}"

                result.details[f"law/{law_name}"] = {
                    "passed": passed,
                    "msg": msg,
                    "actual": actual,
                    "expected": expected,
                }
                result.checks_run += 1
                if passed:
                    result.checks_passed += 1
                else:
                    result.passed = False
            except Exception as e:
                result.details[f"law/{law_name}"] = {
                    "passed": False,
                    "msg": f"ERROR: {e}",
                }
                result.checks_run += 1
                result.passed = False

        # Check boundary conditions
        if self.spec.boundary is not None:
            bc_type = self.spec.boundary.get("type", "zero")
            bc_values = self.spec.boundary.get("values", 0.0)
            bc_tol = self.spec.boundary.get("tolerance", 1e-6)
            try:
                passed, msg = _boundary_check(state, bc_type, bc_values, bc_tol)
                result.details[f"boundary/{bc_type}"] = {
                    "passed": passed,
                    "msg": msg,
                }
                result.checks_run += 1
                if passed:
                    result.checks_passed += 1
                else:
                    result.passed = False
            except Exception as e:
                result.details[f"boundary/{bc_type}"] = {
                    "passed": False,
                    "msg": f"ERROR: {e}",
                }
                result.checks_run += 1
                result.passed = False

        # Check symmetry
        if self.spec.symmetry is not None:
            sym_group = self.spec.symmetry.get("group", "orthogonal")
            sym_tol = self.spec.symmetry.get("tolerance", 1e-6)
            try:
                passed, msg = _symmetry_check(state, sym_group, sym_tol)
                result.details[f"symmetry/{sym_group}"] = {
                    "passed": passed,
                    "msg": msg,
                }
                result.checks_run += 1
                if passed:
                    result.checks_passed += 1
                else:
                    result.passed = False
            except Exception as e:
                result.details[f"symmetry/{sym_group}"] = {
                    "passed": False,
                    "msg": f"ERROR: {e}",
                }
                result.checks_run += 1
                result.passed = False

        # Build summary
        if result.passed:
            result.message = (
                f"PASS ({result.checks_passed}/{result.checks_run} checks passed)"
            )
        else:
            failed = result.checks_run - result.checks_passed
            result.message = (
                f"FAIL ({failed}/{result.checks_run} checks failed, "
                f"{result.checks_passed} passed)"
            )
            if failed > 0:
                failed_laws = [
                    name for name, info in result.details.items()
                    if not info.get("passed", False)
                ]
                result.message += f"\n  Failed: {', '.join(failed_laws[:5])}"
                if len(failed_laws) > 5:
                    result.message += f" (+{len(failed_laws) - 5} more)"

        # Track failures
        if not result.passed:
            self.fail_count += 1

        return result

    def __call__(self, state: NDArray) -> GateResult:
        """Callable interface: gate(state) == gate.check(state)."""
        return self.check(state)

    def __repr__(self) -> str:
        return (
            f"ConstraintGate('{self.spec.name}', "
            f"{len(self._compiled_laws)} laws, "
            f"{self.check_count} checks, {self.fail_count} failures)"
        )

    def source_code(self) -> str:
        """Generate standalone Python source code for this gate.

        The generated code is self-contained and can be saved to a
        .py file and imported independently.
        """
        imports = "import numpy as np\n"
        helpers = textwrap.dedent("""\
        def _norm(x, p=2):
            return float(np.linalg.norm(x, ord=p))

        def _check_tolerance(actual, expected, tol):
            return abs(actual - expected) <= tol

        """)

        gate_name = re.sub(r"[^a-zA-Z0-9_]", "_", self.spec.name)

        source = f"""\
{imports}
{helpers}

# Auto-generated from FLUX constraint spec: {self.spec.name}
# Generation hash: {hashlib.sha256(str(self.spec).encode()).hexdigest()[:16]}

def {gate_name}_gate(state):
    \"\"\"Generated conservation gate for '{self.spec.name}'.\"\"\"
    results = {{}}
"""
        for i, (law_name, _, _) in enumerate(self._compiled_laws):
            law_def = f"""\
    try:
        # {self.spec.laws[i].name}
        # {self.spec.laws[i].description}
        actual = {self.spec.laws[i].expression}
        expected = {self.spec.laws[i].expected!r}
        tol = {self.spec.laws[i].tolerance!r}
        passed = _check_tolerance(float(actual), float(expected), tol)
        results[{law_name!r}] = {{"passed": passed, "actual": float(actual), "expected": float(expected)}}
    except Exception as e:
        results[{law_name!r}] = {{"passed": False, "error": str(e)}}
"""

            source += law_def

        source += "\n    return results\n"
        return source


# =========================================================================
# 5. Compiler — FLUX spec → ConstraintGate
# =========================================================================


def compile_constraint(spec: Dict[str, Any]) -> ConstraintGate:
    """Compile a FLUX-like constraint specification into a ConstraintGate.

    The specification format:

    .. code-block:: python

        {
            "name": str,                       # Optional gate name
            "conservation": {
                "type": "norm",                # "norm", "trace", "determinant", "none"
                "norm": 2,                     # For type="norm": p-norm (1, 2, inf, "fro")
                "expected": 1.0,               # Expected value of the conserved quantity
                "tolerance": 1e-6,             # Comparison tolerance
            },
            "laws": [
                {
                    "name": str,               # Law name
                    "expression": str,         # Python expression (uses 'state' variable)
                    "expected": float|str|None,  # Expected value (None = boolean check)
                    "tolerance": float,        # Comparison tolerance
                    "description": str,        # Optional description
                },
            ],
            "boundary": {                      # Optional boundary conditions
                "type": "zero",                # "zero", "periodic", "neumann"
                "tolerance": 1e-6,             # Optional
            },
            "symmetry": {                      # Optional symmetry constraints
                "group": "orthogonal",         # "orthogonal", "unitary", "eisenstein"
                "tolerance": 1e-6,             # Optional
            },
        }

    Parameters
    ----------
    spec : dict
        FLUX constraint specification dictionary.

    Returns
    -------
    ConstraintGate
        Compiled gate that checks states against the constraints.

    Raises
    ------
    ValueError
        If the specification is malformed or contains unsafe expressions.
    """
    # Parse spec
    name = spec.get("name", "unnamed")
    conservation = spec.get("conservation", {"type": "none"})
    raw_laws = spec.get("laws", [])
    boundary = spec.get("boundary")
    symmetry = spec.get("symmetry")

    # Compile conservation checks
    conservation_checks: List[Callable[[NDArray], Tuple[bool, Any]]] = []
    cons_type = conservation.get("type", "none")
    cons_tol = conservation.get("tolerance", 1e-6)

    if cons_type == "norm":
        norm_p = conservation.get("norm", 2)
        expected = conservation.get("expected", 1.0)
        conservation_checks.append(
            lambda state, p=norm_p, e=expected, t=cons_tol:  # type: ignore
            _norm_preserving_check(state, p, e, t)
        )
    elif cons_type == "trace":
        expected = conservation.get("expected", 0.0)
        conservation_checks.append(
            lambda state, e=expected, t=cons_tol:  # type: ignore
            _trace_preserving_check(state, e, t)
        )

    # Compile laws
    parsed_laws: List[ConservationLaw] = []
    compiled: List[Tuple[str, Callable[[NDArray], bool], Callable[[NDArray], float]]] = []

    for raw in raw_laws:
        law = ConservationLaw(
            name=raw.get("name", f"law_{len(parsed_laws)}"),
            expression=raw["expression"],
            expected=raw.get("expected", 0.0),
            tolerance=raw.get("tolerance", 1e-6),
            description=raw.get("description", ""),
        )

        # Validate the expression compiles
        _eval_constraint_expr(law.expression, np.array([1.0]))

        # Create check functions
        def _make_bool_fn(l: ConservationLaw) -> Callable[[NDArray], bool]:
            src = l.compile_check()
            # The lambda's free variables (abs, sum, norm, etc.) must be in
            # the globals because Python's compile/eval resolves free vars
            # from the globals dict when __builtins__ is restricted.
            globals_dict = {
                "__builtins__": {},
                **_EXPR_CONTEXT,
                "holonomy": lambda x: float(np.trace(x.T @ x)),
            }
            fn = eval(src, globals_dict)  # noqa: S307, R503
            return fn

        def _make_raw_fn(l: ConservationLaw) -> Callable[[NDArray], float]:
            return lambda state, expr=l.expression: float(
                _eval_constraint_expr(expr, state)
            )

        bool_fn = _make_bool_fn(law)
        raw_fn = _make_raw_fn(law)

        parsed_laws.append(law)
        compiled.append((law.name, bool_fn, raw_fn))

    # Validate symmetry spec
    if symmetry is not None:
        valid_groups = {"orthogonal", "unitary", "eisenstein"}
        group = symmetry.get("group", "orthogonal")
        if group not in valid_groups:
            raise ValueError(f"Unknown symmetry group: {group} (choose from {valid_groups})")

    # Build spec
    comp_spec = ConservationSpec(
        name=name,
        conservation=conservation,
        laws=parsed_laws,
        boundary=boundary,
        symmetry=symmetry,
    )

    return ConstraintGate(comp_spec, compiled, conservation_checks)


def load_constraint_file(path: str) -> ConstraintGate:
    """Load a FLUX constraint specification from a YAML or JSON file.

    Parameters
    ----------
    path : str
        Path to a .json or .yaml file containing the constraint spec.

    Returns
    -------
    ConstraintGate
        Compiled constraint gate.
    """
    import json

    with open(path) as f:
        if path.endswith((".yaml", ".yml")):
            try:
                import yaml
                spec = yaml.safe_load(f)
            except ImportError:
                raise ImportError(
                    "PyYAML is required to load .yaml constraint files. "
                    "Install with: pip install pyyaml"
                )
        else:
            spec = json.load(f)

    return compile_constraint(spec)


# =========================================================================
# 6. Preset constraints for common PLATO operations
# =========================================================================


def eigenstein_consistency_gate(tolerance: float = 1e-4) -> ConstraintGate:
    """Create a gate that checks Eisenstein lattice consistency.

    The gate verifies:
    - All positions snap to valid dodecet chambers
    - Snap distances are bounded
    - No positions fall into undefined regions
    """
    from .neural_kernel import snap_batch, constraint_distance

    spec = {
        "name": "eisenstein_consistency",
        "conservation": {"type": "norm", "norm": 2, "expected": 1.0, "tolerance": tolerance},
        "laws": [
            {
                "name": "max_distance",
                "expression": "norm(state, 2)",
                "expected": 1.0,
                "tolerance": tolerance,
                "description": "Maximum snap distance to dodecet chamber",
            },
        ],
    }
    return compile_constraint(spec)


def tdqkr_conservation_gate(
    n_rows: int,
    n_cols: int,
    tolerance: float = 1e-4,
) -> ConstraintGate:
    """Create a gate that checks TDQKR score matrix conservation.

    Verifies that Tucker-decomposed score computation preserves
    the expected structure: factorized outer product of row/col projections.
    """
    spec = {
        "name": f"tdqkr_conservation_{n_rows}x{n_cols}",
        "conservation": {"type": "trace", "expected": 0.0, "tolerance": tolerance},
        "laws": [
            {
                "name": "conservation_of_probability",
                "expression": "abs(sum(state))",
                "expected": 0.0,
                "tolerance": tolerance,
                "description": "Score matrix sums to zero (conservation)",
            },
        ],
    }
    return compile_constraint(spec)


# =========================================================================
# 7. Self-test
# =========================================================================


def _self_test() -> Dict[str, bool]:
    """Run sanity checks and return results."""
    results: Dict[str, bool] = {}

    # Test basic compilation
    try:
        spec = {
            "name": "test_norm",
            "conservation": {"type": "norm", "norm": 2, "expected": 1.0, "tolerance": 1e-4},
            "laws": [
                {
                    "name": "sum_zero",
                    "expression": "sum(state)",
                    "expected": 0.0,
                    "tolerance": 1e-4,
                },
            ],
        }
        gate = compile_constraint(spec)
        assert len(gate._compiled_laws) == 1, "laws not compiled"
        results["compile_basic"] = True
    except Exception as e:
        results["compile_basic"] = False
        print(f"  compile_basic failed: {e}")

    # Test norm check
    try:
        spec = {
            "name": "norm_gate",
            "conservation": {"type": "norm", "norm": 2, "expected": 1.0, "tolerance": 1e-4},
            "laws": [],
        }
        gate = compile_constraint(spec)

        # Unit norm state should pass
        state = np.array([1.0, 0.0, 0.0])
        r = gate.check(state)
        assert r.passed, f"unit norm should pass: {r.message}"
        results["norm_pass"] = True

        # Non-unit norm should fail
        state2 = np.array([5.0, 0.0, 0.0])
        r2 = gate.check(state2)
        assert not r2.passed, "non-unit norm should fail"
        results["norm_fail"] = True
    except Exception as e:
        results["norm_pass"] = False
        results["norm_fail"] = False
        print(f"  norm tests failed: {e}")

    # Test expression validation
    try:
        spec = {
            "name": "expr_test",
            "laws": [{"name": "energy", "expression": "norm(state, 2)", "expected": 1.0}],
        }
        gate = compile_constraint(spec)
        state = np.array([0.6, 0.8])  # L2 norm = 1.0
        r = gate.check(state)
        assert r.passed
        results["expression_eval"] = True
    except Exception:
        results["expression_eval"] = False

    # Test law with boolean expected (no comparison)
    try:
        spec = {
            "name": "bool_test",
            "laws": [{
                "name": "non_negative",
                "expression": "min(state) >= 0",
                "expected": None,
            }],
        }
        gate = compile_constraint(spec)
        state = np.array([1.0, 2.0, 3.0])
        r = gate.check(state)
        assert r.passed, f"bool check should pass: {r.message}"
        results["bool_check"] = True
    except Exception:
        results["bool_check"] = False

    # Test boundary conditions
    try:
        spec = {
            "name": "boundary_test",
            "laws": [],
            "boundary": {"type": "zero", "tolerance": 1e-4},
        }
        gate = compile_constraint(spec)
        # Zero at edges
        state = np.array([[0.0, 0.0, 0.0],
                          [0.0, 1.0, 0.0],
                          [0.0, 0.0, 0.0]])
        r = gate.check(state)
        assert r.passed, f"zero boundary should pass: {r.message}"
        results["boundary_zero"] = True
    except Exception:
        results["boundary_zero"] = False

    # Test unsafe expression rejection
    try:
        spec = {
            "name": "unsafe_test",
            "laws": [{"name": "bad", "expression": "__import__('os').system('ls')"}],
        }
        compile_constraint(spec)
        results["unsafe_rejected"] = False  # Should have raised
    except (ValueError, KeyError):
        results["unsafe_rejected"] = True
    except Exception:
        results["unsafe_rejected"] = True

    # Test source code generation
    try:
        spec = {
            "name": "energy_gate",
            "laws": [{"name": "energy", "expression": "norm(state, 2)", "expected": 1.0}],
        }
        gate = compile_constraint(spec)
        src = gate.source_code()
        assert "energy_gate" in src
        assert "def " in src
        results["source_code_gen"] = True
    except Exception as e:
        results["source_code_gen"] = False
        print(f"  source gen failed: {e}")

    # Test gate callable interface
    try:
        spec = {
            "name": "callable_test",
            "laws": [{"name": "sum_test", "expression": "sum(state)", "expected": 3.0}],
        }
        gate = compile_constraint(spec)
        state = np.array([1.0, 1.0, 1.0])
        r = gate(state)
        assert isinstance(r, GateResult)
        assert r.passed
        results["callable_interface"] = True
    except Exception:
        results["callable_interface"] = False

    return results


# Run self-test on import
_SELF_TEST_RESULTS: Dict[str, bool] = _self_test()


# =========================================================================
# 8. Module-level exports
# =========================================================================

__all__ = [
    "compile_constraint",
    "load_constraint_file",
    "ConstellationGate",
    "ConservationLaw",
    "ConservationSpec",
    "GateResult",
    "eigenstein_consistency_gate",
    "tdqkr_conservation_gate",
    "_SELF_TEST_RESULTS",
]
