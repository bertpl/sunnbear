"""This formula is the cosine integral Ci, ``Ci(x*exp(-c/n))``, on an interval next to its singularity at 0."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX
from sunnbear._core.utils.math_functions import cosine_integral


class CosineIntegralCiParamConditions(ParamConditionsEnum):
    """`CosineIntegralCiParamConditions` holds the conditions on the parameters of `CosineIntegralCi`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    LOWER_BOUND_LIES_BETWEEN_0_AND_LAST_CREST = r"$0 < \param{a} < \left(2 \param{n} - \frac{3}{2}\right) \pi$"
    FUNCTION_IS_NEGATIVE_AT_LOWER_BOUND = (
        r"$\operatorname{Ci}(\param{a}) < 0$, so that $f$ has opposite signs at both bounds; the lower bound then lies "
        "below the first root or in 1 of the troughs"
    )


class CosineIntegralCi(Formula):
    """`CosineIntegralCi` is ``Ci(x*exp(-c/n))`` on ``[a, (2*n - 3/2)*pi]``, which ends at the ``n``-th crest of ``Ci``.

    ``Ci(x)`` is minus the integral of ``cos(t)/t`` over ``t`` from ``x`` to infinity.

    ``Ci`` rises from minus infinity at its logarithmic singularity at 0, through its 1st zero at 0.6165, to its 1st and
    highest crest, about 0.47 at ``x = pi/2``. It then oscillates about 0 in waves whose height shrinks as ``1/x``.

    - ``n`` is an integer of at least 1. The upper bound is the ``n``-th crest.
    - ``a`` is the lower bound, and so also the distance of the lower bound from the singularity at 0. ``Ci(a)`` is
      negative: ``a`` lies below the 1st zero, or in 1 of the troughs. With ``a`` below the 1st zero, the interval holds
      ``2*n - 1`` roots.

    The upper bound is a crest, because the function is negative at ``a`` and positive at every crest. At a freely
    chosen upper bound, the function would often be negative too, and so have the same sign at both bounds.

    ``c`` scales x, so that the singularity never moves into the interval, and a root at ``x0`` moves to
    ``x0*exp(c/n)``. ``c`` is divided by ``n``, so that it moves the last waves, which lie near ``x = 2*pi*n``, by about
    the same distance at every ``n``.

    References:
        - NIST Digital Library of Mathematical Functions, §6.2 for the definition, and §6.13 for the zeros.
          https://dlmf.nist.gov/6.2
    """

    number = (2, 7, 3, 4)
    name = "Cosine integral Ci"
    stable_id = "x20efcaa"
    param_names = ("n", "a")
    param_conditions = (CosineIntegralCiParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, a: float) -> float:
        """Evaluate ``Ci(x*exp(-c/n))``."""
        return cosine_integral(x * math.exp(-c / n))

    def interval_bounds(self, n: float, a: float) -> tuple[float, float]:
        """Return the interval ``[a, (2*n - 3/2)*pi]``."""
        return (a, (2.0 * n - 1.5) * math.pi)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 for intervals with only the 1st root, and 1 for intervals with many roots.

        - Only the 1st root: ``n = 1``, with ``a`` from 2^-1000 to 2^-100. The singularity is only logarithmic, so ``a``
          hardly changes the difficulty, and 10 values of ``a`` are enough.
        - Many roots: ``n`` from 2 to 2^30, with ``a`` from 2^-60 to 1/2.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("a", -1000.0, -100.0, 100.0, ParamNotation.POW2),
                ),
                summary=("The interval holds only the first root and reaches extremely close to the singularity at 0."),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("a", -60.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=200,
                summary=(
                    "The interval holds from a few to an extremely large number of roots, on waves that get ever "
                    "lower. More roots are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, a: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = CosineIntegralCiParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)

        _, x_last_crest = self.interval_bounds(n, a)
        if not 0.0 < a < x_last_crest:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_BETWEEN_0_AND_LAST_CREST)
        elif not cosine_integral(a) < 0.0:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NEGATIVE_AT_LOWER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # Ci(1), Ci(pi/2) at the 1st crest, and Ci(3*pi/2) at the deepest of the troughs
        FormulaTestCase.value(params={"n": 2.0, "a": 0.25}, x=1.0, c=0.0, expected=0.33740392290096813, rtol=1e-14),
        FormulaTestCase.value(
            params={"n": 1.0, "a": 0.25}, x=0.5 * math.pi, c=0.0, expected=0.47200065143956865, rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"n": 2.0, "a": 0.25}, x=1.5 * math.pi, c=0.0, expected=-0.19840756069235804, rtol=1e-14
        ),
        # c = 2*log(2) at n = 2 scales x by 1/2
        FormulaTestCase.value(
            params={"n": 2.0, "a": 0.25}, x=2.0, c=2.0 * math.log(2.0), expected=0.33740392290096813, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"n": 0.0, "a": 0.25}),
        FormulaTestCase.invalid(params={"n": 1.5, "a": 0.25}),
        FormulaTestCase.invalid(params={"n": 1.0, "a": 0.0}),  # the lower bound on the singularity
        FormulaTestCase.invalid(params={"n": 1.0, "a": 0.75}),  # the function positive at the lower bound
        FormulaTestCase.invalid(params={"n": 1.0, "a": 4.0}),  # the lower bound above the upper bound
        FormulaTestCase.interval_bounds(params={"n": 2.0, "a": 4.0}, expected=(4.0, 2.5 * math.pi)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class CosineIntegralCiPresentation(FormulaPresentation, formula=CosineIntegralCi):
    """This class declares what a reader sees of `CosineIntegralCi`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The number of crests of $\operatorname{Ci}$ up to the upper bound, which is the last of them.",
        ),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning=(
                "The lower bound of the interval, and so also the distance of that bound from the singularity at 0."
            ),
        ),
    )
    expression = r"\operatorname{Ci}\left(\x e^{-\c / \param{n}}\right)"
    interval = r"\left[\param{a}, \left(2 \param{n} - \frac{3}{2}\right) \pi\right]"
    summary = (
        "The cosine integral Ci, which rises from minus infinity at its singularity at 0 and then oscillates about 0 "
        "in waves that get ever lower. The interval holds from 1 to very many roots."
    )
    notes = (
        r"$\operatorname{Ci}(\x)$ is the cosine integral: minus the integral of $\frac{\cos(t)}{t}$ from $\x$ to "
        r"$\infty$. Its first zero lies at about 0.6165. An interval that starts below it holds $2 \param{n} - 1$ "
        r"roots at $\c = 0$.",
        "The upper bound is a crest, because $f$ is negative at the lower bound and positive at every crest. At a "
        "freely chosen upper bound, $f$ would often be negative too, and so have the same sign at both bounds.",
        r"$\c$ stretches the curve along the x-axis, so that the singularity at 0 never moves into the interval. A "
        r"root at $\x = x_0$ moves to $\x = x_0 e^{\c / \param{n}}$ and stays at the same point of the curve.",
        r"$\c$ is divided by $\param{n}$, so that it moves the last waves, which lie near $\x = 2 \pi \param{n}$, by "
        r"about the same distance at every $\param{n}$.",
    )
    effect_of_c = ScalesX()
