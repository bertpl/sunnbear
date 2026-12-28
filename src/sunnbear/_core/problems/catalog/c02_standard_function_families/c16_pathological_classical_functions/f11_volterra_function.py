"""This formula is Volterra's function after 20 steps of its construction, plus a level ``d``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class VolterraFunctionParamConditions(ParamConditionsEnum):
    """`VolterraFunctionParamConditions` holds the conditions on the parameters of `VolterraFunction`."""

    FUNCTION_CHANGES_SIGN_ON_INTERVAL = (
        r"$0 < \param{d} < -\fn{V}\left(\frac{1}{2}\right) \approx 0.0084106$, so that the function changes "
        "sign on the interval"
    )


class VolterraFunction(Formula):
    """`VolterraFunction` is ``V(x - c) + d`` on ``[0, 1/2]``, with Volterra's function ``V`` after 20 steps.

    Step ``k`` of the construction removes an open interval of length ``4^-k`` from the middle of each of the
    ``2^(k-1)`` intervals that remain of ``[0, 1]``; in the limit, the intervals that remain form the
    Smith-Volterra-Cantor set, of measure 1/2.

    On a removed interval, ``V`` is ``t^2*sin(1/t)``, with ``t`` the distance to the nearer end, up to the largest
    critical point ``t0`` of ``t^2*sin(1/t)`` at or below half the interval's length, and constant at its value at
    ``t0`` beyond; this piece is a bump of ``V``. Elsewhere ``V`` is 0, and ``V`` is 1-periodic.

    In the limit, ``V`` is differentiable everywhere, and its derivative is bounded but not Riemann integrable: it is
    discontinuous at every x-value of the Smith-Volterra-Cantor set, a set of positive measure.

    The interval runs from 0, an x-value of the set, to 1/2, the middle of the first removed interval, where ``V`` takes
    its lowest value, ``V(1/2) = -0.0084106…``.

    The construction stops after 20 steps, a constant: the removed intervals of step 20 are ``4^-20 = 2^-40`` long, the
    width that bisection's 40 halvings of the interval resolve. A bump of step ``k`` is at most ``2^-(4*k + 2)`` deep,
    so a later step adds bumps less than ``2^-80`` deep, too shallow to hold a root at the smallest level of the
    recipes, 2^-60.

    ``d`` is the level, the value of f on the Smith-Volterra-Cantor set, so it is positive; this formula adds its
    level, where the family's other formulas subtract theirs. ``d`` lies below ``-V(1/2)``, so that ``f(0) = d > 0`` and
    ``f(1/2) < 0``.

    ``c`` shifts x by ``c`` itself.

    f has a level and no tiny linear term: ``V`` is 0 on the whole Smith-Volterra-Cantor set, so a tiny linear term
    would pick 1 x-value of that set as the root, an arbitrary choice that would decide how hard the test problem is.
    With ``d > 0``, f is ``d`` on that set, and every root lies on a bump of ``V``.
    """

    number = (2, 16, 11)
    name = "Volterra function"
    stable_id = "kpsop7hk"
    param_names = ("d",)
    param_conditions = (VolterraFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float) -> float:
        """Evaluate ``V(x - c) + d``, following the construction to the removed interval that holds ``x - c``."""
        u = x - c
        position = u - math.floor(u)
        lower = 0.0
        upper = 1.0
        length = 1.0
        # the number of steps is a constant; the class docstring says why
        for _ in range(20):
            length *= 0.25
            middle = 0.5 * (lower + upper)
            left = middle - 0.5 * length
            right = middle + 0.5 * length
            if position <= left:
                upper = left
            elif position >= right:
                lower = right
            else:
                # t0 = 1/s, for the smallest s >= s_min = 1/half_length at which the slope of t^2*sin(1/t),
                # 2*t*sin(1/t) - cos(1/t), is 0, that is, where tan(s) = s/2. Each interval (k*pi, (k + 1/2)*pi) holds 1
                # root of tan(s) = s/2; the smallest s is the root for k = floor(s_min/pi) if that root is at least
                # s_min, and the root for k + 1 otherwise.
                half_length = 0.5 * length
                s_min = 1.0 / half_length
                k = math.floor(s_min / math.pi)
                while True:
                    # Newton's method on 2*sin(s) - s*cos(s), from the root's asymptotic value
                    s = (k + 0.5) * math.pi - 2.0 / ((k + 0.5) * math.pi)
                    for _ in range(8):
                        s -= (2.0 * math.sin(s) - s * math.cos(s)) / (math.cos(s) + s * math.sin(s))
                    if s >= s_min:
                        break
                    k += 1
                t0 = 1.0 / s
                distance = min(position - left, right - position)
                if distance > t0:
                    value = t0 * t0 * math.sin(s)
                else:
                    value = distance * distance * math.sin(1.0 / distance)
                return value + d
        return d

    def interval_bounds(self, d: float) -> tuple[float, float]:
        """Return the interval ``[0, 1/2]``."""
        return (0.0, 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 1 recipe, which sweeps ``d`` from 2^-60 to 2^-7 in steps of 0.25 in the exponent.

        - The sweep's upper end, 2^-7, is its largest value below ``-V(1/2)``, about 0.0084.
        - The sweep's lower end, 2^-60: below about 2^-40, the empirical difficulty index rises only slowly as ``d``
          halves, so the sweep reaches no further than 2^-60.
        - The steps of 0.25 in the exponent give 4 levels per halving of ``d``, so that the sweep resolves the rise of
          the empirical difficulty index down to 2^-20.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", -60.0, -7.0, 0.25, ParamNotation.POW2),),
                summary=(
                    "From a single root, on the deepest bump, to trillions of roots, spread over that bump and far "
                    "shallower ones. Test problems get harder as the level approaches 0."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = VolterraFunctionParamConditions
        # at d = 0, f is V(x - c) itself
        value_at_one_half = self.bind_xc_fun((0.0,))(0.5, 0.0)
        if not 0.0 < d < -value_at_one_half:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_CHANGES_SIGN_ON_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 2.0**-10}, x=0.0, c=0.0, expected=2.0**-10),  # 0 lies on the set
        # the x-value 3/8, an end of the first removed interval, lies on the set
        FormulaTestCase.value(params={"d": 2.0**-10}, x=0.375, c=0.0, expected=2.0**-10),
        # the plateau of the first removed interval, (3/8, 5/8): t0^2*sin(1/t0), with 1/t0 in (3*pi, 3.5*pi)
        FormulaTestCase.value(params={"d": 2.0**-10}, x=0.5, c=0.0, expected=-0.0084106351625752 + 2.0**-10),
        # x lies 1/16 from the end 3/8, below t0, which is about 0.0925
        FormulaTestCase.value(params={"d": 2.0**-10}, x=0.4375, c=0.0, expected=0.0625**2 * math.sin(16.0) + 2.0**-10),
        # in the removed interval (5/32, 7/32) of step 2, 0.00375 from its lower end
        FormulaTestCase.value(
            params={"d": 2.0**-10},
            x=0.16,
            c=0.0,
            expected=(0.16 - 0.15625) ** 2 * math.sin(1.0 / (0.16 - 0.15625)) + 2.0**-10,
        ),
        FormulaTestCase.value(  # c moves it
            params={"d": 2.0**-10}, x=0.6875, c=0.25, expected=0.0625**2 * math.sin(16.0) + 2.0**-10
        ),
        FormulaTestCase.value(  # V is 1-periodic
            params={"d": 2.0**-10}, x=-0.5625, c=0.0, expected=0.0625**2 * math.sin(16.0) + 2.0**-10
        ),
        FormulaTestCase.invalid(params={"d": 0.0}),
        FormulaTestCase.invalid(params={"d": -(2.0**-10)}),
        FormulaTestCase.invalid(params={"d": 0.0085}),
        FormulaTestCase.interval_bounds(params={"d": 2.0**-10}, expected=(0.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class VolterraFunctionPresentation(FormulaPresentation, formula=VolterraFunction):
    """This class declares what a reader sees of `VolterraFunction`."""

    param_presentations = (
        ParamPresentation(
            "d", latex_symbol="d", meaning="The level, the value of the function on the Smith-Volterra-Cantor set."
        ),
    )
    definitions = (
        (
            r"\fn{V}(\x)",
            (
                r"\begin{cases} "
                r"0 & \text{if no removed interval holds } \x - \lfloor \x \rfloor \\ "
                r"t^2 \sin\left(\frac{1}{t}\right) & \text{if } t \le t_0 \\ "
                r"t_0^2 \sin\left(\frac{1}{t_0}\right) & \text{otherwise} "
                r"\end{cases}"
            ),
        ),
    )
    expression = r"\fn{V}(\x - \c) + \param{d}"
    interval = r"\left[0, \frac{1}{2}\right]"
    summary = (
        r"Volterra's function after 20 steps of its construction, plus a level: the function equals the level on "
        r"the Smith-Volterra-Cantor set, of measure $\frac{1}{2}$, and has bumps of the form "
        r"$t^2 \sin\left(\frac{1}{t}\right)$ next to the ends of the removed intervals, on which its roots lie."
    )
    notes = (
        (
            "A removed interval is one of those of the first 20 steps of the construction of the "
            r"Smith-Volterra-Cantor set: step $k$ removes an open interval of length $4^{-k}$ from the middle of "
            r"each of the $2^{k-1}$ intervals that remain of $[0, 1]$. For $\x - \lfloor \x \rfloor$ in a removed "
            r"interval, $t$ is its distance to the nearer end of that interval, and $t_0$ is the largest critical "
            r"point of $t^2 \sin\left(\frac{1}{t}\right)$ at or below half the interval's length, the largest "
            r"solution of $\tan\left(\frac{1}{t_0}\right) = \frac{1}{2 t_0}$ there."
        ),
        (
            r"$\fn{V}$ is 0 on the whole Smith-Volterra-Cantor set, a set of measure $\frac{1}{2}$, not only "
            r"near 1 root. A tiny linear term would make $f$ nonzero there only by fixing the x-value of that set "
            r"at which $f$ changes sign, and any x-value of the set would serve as well as another, so the choice "
            r"would be arbitrary. The level $\param{d}$ instead lifts $f$ to $\param{d}$ on the whole set, so "
            r"every root lies on a bump of $\fn{V}$."
        ),
        (
            r"The construction stops after 20 steps, where the removed intervals are $4^{-20} = 2^{-40}$ long, the "
            r"resolution of bisection's 40 halvings; a later step only adds bumps less than $2^{-80}$ deep, too "
            r"shallow to hold a root at any of the formula's levels, the smallest of which is $2^{-60}$."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
