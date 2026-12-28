"""This formula is built on ``x^(1/x)``, extended to a negative x.

Its root lies at the jump of that function at 0, or at its point (1, 1).
"""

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE, tiny_linear_term

# `SelfRootFunction` limits its signed power ``g``, which falls to minus infinity left of 0, to at least this value.
#
# Any limit from -10 to -10^30 hardly changes the difficulty of a test problem. Far beyond that, Ridders' method fails
# in float64, because ``g`` is tiny right of 0 and the method divides by 0 once 2 values lie more than about 308 orders
# of magnitude apart.
_LOWEST_G = -1e10
# At ``z0 = 1``, `SelfRootFunction` is about ``ln(z)*z^(-p)`` far right of the root, with ``z = 1 + u`` and
# ``u = x - b*c``, the offset from the root. With ``p`` and ``b`` no larger than these values, f stays above 10^-230 at
# the interval's upper bound at every ``c`` that keeps the root inside the interval, so f does not underflow there.
_HIGHEST_P = 100.0
_HIGHEST_B = 100.0


class SelfRootFunctionParamConditions(ParamConditionsEnum):
    """`SelfRootFunctionParamConditions` holds the conditions on the parameters of `SelfRootFunction`."""

    P_AND_B_ARE_IN_RANGE = (
        r"$0 < \param{p} \le 100$ and $0 < \param{b} \le 100$, so that, at $\param{z0} = 1$, $f$ does not "
        r"underflow at the interval's upper bound"
    )
    Z0_IS_0_OR_1 = r"$\param{z0}$ is 0 or 1"


class SelfRootFunction(Formula):
    """`SelfRootFunction` is ``g(z0 + u) - g(z0)`` plus a tiny linear term, on ``[-b, b]``, with ``u = x - b*c``.

    ``h(z)`` is the `signed_power` of ``z`` with the power ``-p``, and ``g(z)`` is the `signed_power` of ``z`` with the
    power ``h(z)``. At ``p = 1``, ``h(z)`` is ``1/z``, so ``g(z)`` is ``z^(1/z)`` for a positive ``z``. In general:

    - for ``z > 0``, g is ``z^(z^(-p))``, which is extremely flat next to 0 and passes through the point (1, 1);
    - at ``z = 0``, g is 0;
    - for ``z < 0``, g is ``-abs(z)^(-abs(z)^(-p))``, which falls to minus infinity toward 0, so the formula limits it
      to at least `_LOWEST_G`.

    The parameters are:

    - ``p``, the power inside the exponent ``h(z)``, which sets how fast ``h(z)`` grows toward ``z = 0``;
    - ``z0``, the argument of g at the root, which is 0 or 1:

      - at ``z0 = 0``, the root is the jump of g, with a flat side on its right;
      - at ``z0 = 1``, f is smooth at its root, with slope 1, and nearly a line on a narrow interval;
    - ``b``, half the width of the interval.

    f has 1 root. At ``z0 = 1``, f has 1 root also when the interval contains the jump of g, because g is below 1
    everywhere left of ``z = 1`` and above 1 everywhere right of it.

    ``c`` shifts x by ``b`` per unit of ``c``, so the root lies at ``x = b*c``.

    At ``z0 = 0``, g underflows to 0 close to the root on its right, and the linear term keeps the function from being
    exactly 0 there, as `SignedPower1` explains for the same term.
    """

    number = (3, 1, 3, 2)
    name = "Self-root function"
    stable_id = "hbr76js9"
    param_names = ("p", "z0", "b")
    param_conditions = (SelfRootFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, z0: float, b: float) -> float:
        """Evaluate ``g(z0 + u) - g(z0)`` plus the linear term, without cancellation next to the root.

        ``g(z0)`` is ``z0``, because g is 0 at 0 and 1 at 1. The exponent ``abs(z)^(-p)`` is computed as ``exp(-p*v)``
        with ``v = ln(abs(z))``; at ``z0 = 1`` and ``z > 0``, `math.log1p` gives ``v`` and `math.expm1` gives the
        difference, so that f keeps full precision next to the root. Limiting ``-p*v`` to 700 keeps the exponent finite;
        where the limit applies, g is 0 or `_LOWEST_G` anyway.
        """
        u = x - b * c
        z = z0 + u
        if z > 0.0 and z0 == 1.0:
            v = math.log1p(u)
            difference = math.expm1(v * math.exp(min(-p * v, 700.0)))
        elif z > 0.0:
            v = math.log(z)
            difference = math.exp(v * math.exp(min(-p * v, 700.0)))
        elif z == 0.0:
            difference = -z0
        else:
            v = math.log(-z)
            log_of_abs_g = -v * math.exp(min(-p * v, 700.0))
            if log_of_abs_g < math.log(-_LOWEST_G):
                difference = -math.exp(log_of_abs_g) - z0
            else:
                difference = _LOWEST_G - z0
        return difference + tiny_linear_term(u)

    def interval_bounds(self, p: float, z0: float, b: float) -> tuple[float, float]:
        """Return the interval ``[-b, b]``."""
        return (-b, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 with the root at the jump of g, and 1 with the root at its point (1, 1).

        - The recipe with the root at the jump sweeps only ``p``, over a range that holds the hardest test problems,
          near ``p = 0.04``.
        - In the recipe with the root at (1, 1), the smallest ``b`` is close to the narrowest half-width at which
          candidate validation does not reject the function as linear.
        - The recipe with the root at (1, 1) takes a subset of the ``(p, b)`` pairs that is spread over both ranges,
          because on a narrow interval f is nearly ``u - p*u^2``, so how far f deviates from a line depends on ``p*b``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("p", -3.0, 1.0, 0.05, ParamNotation.POW10),
                    ParamAxis("z0", 0.0, 0.0, 1.0),
                    ParamAxis("b", 1.0, 1.0, 1.0),
                ),
                summary=(
                    r"The root lies at the jump. Test problems are hardest at intermediate values of $\param{p}$, and "
                    "get easier toward both ends of its range."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", -2.0, 2.0, 0.1, ParamNotation.POW10),
                    ParamAxis("z0", 1.0, 1.0, 1.0),
                    ParamAxis("b", -10.0, 2.0, 0.1, ParamNotation.POW10),
                ),
                n_tuples=300,
                summary=(
                    "The root lies on the smooth part. The function ranges from nearly a straight line to one whose "
                    "interval also holds the jump."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, z0: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SelfRootFunctionParamConditions
        if not (0.0 < p <= _HIGHEST_P and 0.0 < b <= _HIGHEST_B):
            return ParamTupleValidity.new_invalid(conditions.P_AND_B_ARE_IN_RANGE)
        elif z0 not in (0.0, 1.0):
            return ParamTupleValidity.new_invalid(conditions.Z0_IS_0_OR_1)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at p = 1 and z0 = 0, f is (1/2)^2 at x = 1/2 and -(1/2)^(-2) at x = -1/2
        FormulaTestCase.value(params={"p": 1.0, "z0": 0.0, "b": 1.0}, x=0.5, c=0.0, expected=0.25, rtol=1e-14),
        FormulaTestCase.value(params={"p": 1.0, "z0": 0.0, "b": 1.0}, x=-0.5, c=0.0, expected=-4.0, rtol=1e-14),
        FormulaTestCase.value(params={"p": 1.0, "z0": 0.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root
        # g is limited left of the jump, and underflows to 0 right of it, so only the linear term is left there
        FormulaTestCase.value(params={"p": 1.0, "z0": 0.0, "b": 1.0}, x=-(2.0**-10), c=0.0, expected=_LOWEST_G),
        FormulaTestCase.value(
            params={"p": 1.0, "z0": 0.0, "b": 1.0},
            x=2.0**-10,
            c=0.0,
            expected=2.0**-10 * TINY_LINEAR_TERM_SLOPE,
            rtol=1e-12,
            atol=0.0,
        ),
        # at p = 1 and z0 = 1, f is g(2) - 1, g(0) - 1, g(-1) - 1 and g(-2) - 1 at x = 1, -1, -2 and -3
        FormulaTestCase.value(
            params={"p": 1.0, "z0": 1.0, "b": 4.0}, x=1.0, c=0.0, expected=math.sqrt(2.0) - 1.0, rtol=1e-14
        ),
        FormulaTestCase.value(params={"p": 1.0, "z0": 1.0, "b": 4.0}, x=-1.0, c=0.0, expected=-1.0),
        FormulaTestCase.value(params={"p": 1.0, "z0": 1.0, "b": 4.0}, x=-2.0, c=0.0, expected=-2.0),
        FormulaTestCase.value(
            params={"p": 1.0, "z0": 1.0, "b": 4.0}, x=-3.0, c=0.0, expected=-math.sqrt(0.5) - 1.0, rtol=1e-14
        ),
        # c moves the root to b*c, here 1
        FormulaTestCase.value(params={"p": 1.0, "z0": 1.0, "b": 4.0}, x=1.0, c=0.25, expected=0.0),
        FormulaTestCase.invalid(params={"p": 0.0, "z0": 1.0, "b": 1.0}),
        FormulaTestCase.invalid(params={"p": 200.0, "z0": 1.0, "b": 1.0}),
        FormulaTestCase.invalid(params={"p": 1.0, "z0": 0.5, "b": 1.0}),
        FormulaTestCase.invalid(params={"p": 1.0, "z0": 1.0, "b": 0.0}),
        FormulaTestCase.invalid(params={"p": 1.0, "z0": 1.0, "b": 200.0}),
        FormulaTestCase.interval_bounds(params={"p": 1.0, "z0": 1.0, "b": 4.0}, expected=(-4.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SelfRootFunctionPresentation(FormulaPresentation, formula=SelfRootFunction):
    """This class declares what a reader sees of `SelfRootFunction`."""

    param_presentations = (
        ParamPresentation(
            "p",
            latex_symbol="p",
            meaning=r"The power inside the exponent $\fn{h}(\x)$, which sets how fast that exponent grows as $\x$ "
            "approaches 0.",
        ),
        ParamPresentation("z0", latex_symbol="z_0", meaning=r"The argument of $\fn{g}$ at the root."),
        ParamPresentation("b", latex_symbol="b", meaning="Half the width of the interval."),
    )
    definitions = (
        (r"\fn{h}(\x)", r"\signedpower{\x}{-\param{p}}"),
        (r"\fn{g}(\x)", r"\max\left(\signedpower{\x}{\fn{h}(\x)}, \: -10^{10}\right)"),
        (r"\tmp{u}", r"\x - \param{b} \, \c"),
    )
    expression = r"\fn{g}(\param{z0} + \tmp{u}) - \fn{g}(\param{z0}) + \tinylinearterm{\tmp{u}}"
    interval = r"[-\param{b}, \param{b}]"
    summary = (
        r"A function built on $\x^{1/\x}$, extended to negative $\x$. At $\param{z0} = 0$ the root is a jump, from a "
        r"large negative value on its left to an extremely flat side on its right. At $\param{z0} = 1$ the function is "
        "smooth at its root, and nearly a straight line on a narrow interval."
    )
    notes = (
        r"At $\param{p} = 1$, $\fn{h}(\x)$ is $1/\x$, so $\fn{g}(\x)$ is $\x^{1/\x}$ for $\x > 0$. The formula "
        r'"Self-power function" is built on $\x^{\x}$ instead.',
        r"Left of 0, $\signedpower{\x}{\fn{h}(\x)}$ falls to minus infinity toward 0. The maximum with $-10^{10}$ "
        r"keeps $f$ finite there.",
        r"At $\param{z0} = 0$, $\fn{g}$ underflows to 0 close to the root on its right, so $f$ is "
        r"$\tinylinearterm{\tmp{u}}$ alone there.",
        r"At $\param{z0} = 1$, $f$ has 1 root, also where the interval holds the jump of $\fn{g}$: $\fn{g}(\x)$ is "
        r"below 1 for every $\x < 1$ and above 1 for every $\x > 1$.",
        r"At $\param{z0} = 1$ and $\tmp{u} > -1$, the formula computes $\fn{g}(1 + \tmp{u}) - 1$ as "
        r"$$\exp\left(v \, e^{-\param{p} v}\right) - 1, \quad v = \ln(1 + \tmp{u}),$$ with $\exp(\cdot) - 1$ and "
        r"$\ln(1 + \tmp{u})$ each computed by a single function, so that $f$ keeps full precision next to its root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda b: b)
