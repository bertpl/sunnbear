"""This formula is the topologist's sine of a power of x, ``sin(x^(-p) - c)``, whose roots accumulate at 0."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsSinePhase
from sunnbear._core.utils.math_functions import topologists_sine, topologists_sine_maximum_x


class GeneralizedTopologistsSineParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `GeneralizedTopologistsSine`."""

    P_IS_POSITIVE_AND_NOT_1 = (
        r"$\param{p} > 0$ and $\param{p} \ne 1$, because $\param{p} = 1$ gives the plain topologist's sine"
    )
    K_IS_POSITIVE_INTEGER = r"$\param{k}$ is an integer of at least 1"


class GeneralizedTopologistsSine(Formula):
    """`GeneralizedTopologistsSine` is ``topologists_sine(x^p, c)``, which is ``sin(x^(-p) - c)``, and -1 at ``x = 0``.

    The interval is ``[0, topologists_sine_maximum_x(k)^(1/p)]``, so that ``x^p`` reaches the x-value of the ``k``-th
    maximum of ``topologists_sine(x, 0)``, counted from the right, at the upper bound. There, ``f = sin(pi/2 - c)`` is
    positive for every ``c`` between ``-pi/2`` and ``pi/2``, the sign opposite to the value -1 at the lower bound
    ``x = 0``.

    The roots are simple, and accumulate at ``x = 0``. Compared with ``p = 1``, a power ``p`` above 1 moves them away
    from ``x = 0``, over the interval, and a power below 1 moves them closer to ``x = 0``.

    `topologists_sine` returns -1 for an argument below 1e-300. At a large ``p``, ``x^p`` drops below 1e-300 at an ``x``
    far above 1e-300, so ``f`` is -1 on a piece next to 0, as at ``x = 0``.

    ``c`` is the phase of the sine, so it moves every root, and the roots still accumulate at ``x = 0``.
    """

    number = (3, 2, 6, 1)
    name = "Generalized topologist's sine"
    stable_id = "jecffm7v"
    param_names = ("p", "k")
    param_conditions = (GeneralizedTopologistsSineParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, k: float) -> float:
        """Evaluate ``topologists_sine(x^p, c)``."""
        return topologists_sine(x**p, c)

    def interval_bounds(self, p: float, k: float) -> tuple[float, float]:
        """Return the interval from 0 to where ``x^p`` reaches the x-value of the ``k``-th maximum of the sine."""
        return (0.0, topologists_sine_maximum_x(k) ** (1.0 / p))

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 1 recipe: a log-spaced range of ``p``, combined with a log-spaced range of ``k``.

        - ``p`` starts at 2^-2, because at a smaller ``p`` the roots crowd so close to ``x = 0`` that validation rejects
          some test problems.
        - ``p`` stops at 2^4, because at a larger ``p`` the number of sign changes that sampling the interval finds
          hardly grows.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("p", -2.0, 4.0, 0.05, ParamNotation.POW2),
                    ParamAxis("k", 0.0, 9.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                ),
                n_tuples=250,
                summary=(
                    r"Roots crowded near $\x = 0$, up to roots spread over the interval. Test problems get harder as "
                    "the roots spread out."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, k: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GeneralizedTopologistsSineParamConditions
        if not (p > 0.0 and p != 1.0):
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE_AND_NOT_1)
        elif not (k >= 1.0 and k == int(k)):
            return ParamTupleValidity.new_invalid(conditions.K_IS_POSITIVE_INTEGER)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at p = 2 and x = sqrt(2/pi), x^(-p) = pi/2, so the sine's argument is pi/2 - c: at c = pi/3, f = sin(pi/6)
        FormulaTestCase.value(
            params={"p": 2.0, "k": 1.0}, x=math.sqrt(2.0 / math.pi), c=math.pi / 3.0, expected=0.5, rtol=1e-14
        ),
        # and at c = -pi/6, f = sin(2*pi/3) = sqrt(3)/2
        FormulaTestCase.value(
            params={"p": 2.0, "k": 1.0},
            x=math.sqrt(2.0 / math.pi),
            c=-math.pi / 6.0,
            expected=math.sqrt(0.75),
            rtol=1e-14,
        ),
        FormulaTestCase.value(params={"p": 0.5, "k": 4.0}, x=0.0, c=0.4, expected=-1.0),
        FormulaTestCase.invalid(params={"p": 1.0, "k": 1.0}),
        FormulaTestCase.invalid(params={"p": 0.0, "k": 1.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "k": 0.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "k": 1.5}),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "k": 1.0}, expected=(0.0, math.sqrt(2.0 / math.pi))),
        # topologists_sine_maximum_x(k) is 1/((2*k - 3/2)*pi), which is 2/(9*pi) at k = 3; at p = 1/2 the bound is its
        # square
        FormulaTestCase.interval_bounds(params={"p": 0.5, "k": 3.0}, expected=(0.0, (2.0 / (9.0 * math.pi)) ** 2)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GeneralizedTopologistsSinePresentation(FormulaPresentation, formula=GeneralizedTopologistsSine):
    """This class declares what a reader sees of `GeneralizedTopologistsSine`."""

    param_presentations = (
        ParamPresentation(
            "p", latex_symbol="p", meaning=r"The power of $\x$ in the argument of the topologist's sine."
        ),
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning="The index of the sine's maximum at which the interval ends, counted from the right.",
        ),
    )
    expression = r"\topologistssine{\x^{\param{p}}}{\c}"
    interval = r"\left[0, \left(\left(2 \param{k} - \frac{3}{2}\right) \pi\right)^{-1/\param{p}}\right]"
    summary = (
        r"The topologist's sine of $\x^{\param{p}}$, $\sin(\x^{-\param{p}})$: its simple roots accumulate at $\x = 0$; "
        r"a large $\param{p}$ moves them away from $\x = 0$, over the interval, and a small one moves them closer to "
        r"$\x = 0$."
    )
    notes = (
        r"The interval ends where $\x^{\param{p}}$ reaches the x-value of the $\param{k}$-th maximum of "
        r"$\sin(1/\x)$, counted from the right, so that at $\c = 0$, $f$ is 1 at the upper bound for every "
        r"$\param{p}$ and $\param{k}$.",
        r"This formula builds on the test problem “Ill-behaved function 10” of Oliveira and Takahashi (2021): at "
        r"$\param{p} = 1$ it is that problem's function, on another interval.",
    )
    effect_of_c = ShiftsSinePhase()
