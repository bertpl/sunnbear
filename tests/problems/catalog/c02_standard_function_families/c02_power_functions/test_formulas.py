"""These tests cover what the power function formulas (category 2.2) add to a plain power:

- the linear term of `SignedPower1`;
- the pairs of ``p`` and ``d`` that give a root inside ``[d, 1]``;
- the finite values of `SignedReciprocalPower` at and next to its pole;
- the root of `FarRootReciprocalPower` at the geometric middle of its interval;
- the values of `FarEdgePower`, which agree with mpmath across the ranges of its recipes, and change sign only at
  its root.
"""

import math

import mpmath
import numpy as np
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c02_power_functions import (
    f05_signed_reciprocal_power,
)
from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.mpmath_comparison import assert_agrees_with_mpmath


@pytest.mark.parametrize("c", [0.3, -0.7])
def test_signed_power_1_is_0_at_its_root_and_nonzero_next_to_it(c):
    """At every power, `SignedPower1` is 0 at its root, and at the floats next to the root it has the sign of
    ``u = x - c/(1 + p)``, also where the power itself underflows to 0.

    Both values of ``c`` put the root away from 0. Next to a root at 0 the floats lie so close together that the
    linear term underflows too.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 1))
    candidates = formula.build_all_candidates()

    # --- act / assert -----------------
    for candidate in candidates:
        [p] = candidate.id.param_values
        root = c / (1.0 + p)
        assert candidate.xc_fun(root, c) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, -math.inf), c) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, math.inf), c) > 0.0, candidate.id


def test_near_edge_power_and_near_pole_power_accept_the_same_pairs_of_power_and_distance():
    """At the powers and the distances common to the sweeps of both formulas, leaving out ``d = 0``, both formulas
    accept the same pairs ``(p, d)``."""
    # --- arrange ----------------------
    near_edge_formula = FormulaRegistry.formula_from_number((2, 2, 3))
    near_pole_formula = FormulaRegistry.formula_from_number((2, 2, 4))
    near_edge_candidates = near_edge_formula.build_all_candidates()
    near_pole_candidates = near_pole_formula.build_all_candidates()

    # --- act --------------------------
    near_edge_pairs = {candidate.id.param_values for candidate in near_edge_candidates if candidate.a > 0.0}
    near_pole_pairs = {candidate.id.param_values for candidate in near_pole_candidates}
    common_powers = {p for p, d in near_edge_pairs} & {p for p, d in near_pole_pairs}
    common_distances = {d for p, d in near_edge_pairs} & {d for p, d in near_pole_pairs}
    near_edge_pairs_at_common_values = {
        (p, d) for p, d in near_edge_pairs if p in common_powers and d in common_distances
    }
    near_pole_pairs_at_common_values = {
        (p, d) for p, d in near_pole_pairs if p in common_powers and d in common_distances
    }

    # --- assert -----------------------
    assert len(near_edge_pairs_at_common_values) == 45
    assert near_edge_pairs_at_common_values == near_pole_pairs_at_common_values


@pytest.mark.parametrize("c", [0.0, 0.3, -0.7])
def test_signed_reciprocal_power_is_finite_at_and_next_to_its_pole(c):
    """At every power, `SignedReciprocalPower` is 0 at its pole, and at the floats next to the pole it has the sign of
    ``u = x - c/(1 + p)`` and an absolute value of at most `MAX_ABS_VALUE`."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 5))
    candidates = formula.build_all_candidates()
    max_abs_value = f05_signed_reciprocal_power.MAX_ABS_VALUE

    # --- act / assert -----------------
    for candidate in candidates:
        [p] = candidate.id.param_values
        pole = c / (1.0 + p)
        value_below = candidate.xc_fun(math.nextafter(pole, -math.inf), c)
        value_above = candidate.xc_fun(math.nextafter(pole, math.inf), c)
        assert candidate.xc_fun(pole, c) == 0.0, candidate.id
        assert -max_abs_value <= value_below < 0.0, candidate.id
        assert 0.0 < value_above <= max_abs_value, candidate.id


def test_far_root_reciprocal_power_is_0_at_its_root_and_nonzero_next_to_it():
    """At ``c = 0``, every candidate of `FarRootReciprocalPower` is exactly 0 at its root ``sqrt(d)``, and has the sign
    of ``sqrt(d) - x`` at the floats next to the root, where ``(sqrt(d)/x)^p`` is within a few ulps of 1."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 6))
    candidates = formula.build_all_candidates()

    # --- act / assert -----------------
    for candidate in candidates:
        _, d = candidate.id.param_values
        root = math.sqrt(d)
        assert candidate.xc_fun(root, 0.0) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, -math.inf), 0.0) > 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, math.inf), 0.0) < 0.0, candidate.id


@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
def test_far_edge_power_agrees_with_mpmath(c):
    """At every candidate, the function agrees with ``(d/p)*(1 - (1 - u/d)^p)``, computed by mpmath."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 7))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        p, d = candidate.id.param_values

        def reference(x: mpmath.mpf, p: float = p, d: float = d) -> mpmath.mpf:
            """Return the power of ``1 - u/d``, scaled to slope 1 at its root."""
            u = x - mpmath.mpf(c)
            return (mpmath.mpf(d) / p) * (1 - (1 - u / d) ** mpmath.mpf(p))

        assert_agrees_with_mpmath(candidate, c=c, root=c, reference=reference)


@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
def test_far_edge_power_changes_sign_only_at_its_root(c):
    """At every candidate, the function is 0 at ``x = c``, and has the sign of ``x - c`` elsewhere."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 7))
    # The offsets go up to 0.7, so that c + offset and c - offset stay inside [-1, 1] for each c
    offsets_from_root = np.geomspace(1e-12, 0.7, 60).tolist()

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        assert candidate.xc_fun(c, c) == 0.0, candidate.id
        assert all(candidate.xc_fun(c + offset, c) > 0.0 for offset in offsets_from_root), candidate.id
        assert all(candidate.xc_fun(c - offset, c) < 0.0 for offset in offsets_from_root), candidate.id
