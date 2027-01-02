"""This formula is the hyperbola ``(x - c)/(1 + w*x)`` with ``w = 1/(1 + d)``, whose pole lies left of the interval."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation


class HyperbolaParamConditions(ParamConditionsEnum):
    """`HyperbolaParamConditions` holds the conditions on the parameters of `Hyperbola`."""

    POLE_LIES_LEFT_OF_INTERVAL = r"$\param{d} > 0$, so that the pole lies left of the interval"
    ROOT_IS_INSIDE_INTERVAL = r"$\param{b} > 0$, so that the root lies inside the interval, for $\c = 0$"


class Hyperbola(Formula):
    """`Hyperbola` is ``(x - c)/(1 + w*x)`` on ``[-1, b]``, with ``w = 1/(1 + d)``.

    The function is a line that levels off. It rises steeply next to its pole at ``-(1 + d)``, and approaches ``1 + d``
    at large ``x``. The Michaelis-Menten equation, which gives the rate of a reaction from the concentration of a
    substance, has this form.

    - ``d`` is the distance from the pole to the lower bound, above 0. The larger it is, the more the function looks
      like a line.
    - ``b`` is the upper bound of the interval, above 0. At ``c = 0``, the root lies at 0, at a distance of 1 from the
      lower bound.

    ``c`` shifts only the line ``x - c`` in the numerator, so the root lies at ``x = c``. The pole stays in place, and
    never enters the interval.

    References:
        - Johnson, K. A., Goody, R. S. (2011). The Original Michaelis Constant: Translation of the 1913 Michaelis-Menten
          Paper. Biochemistry 50(39), 8264-8269. https://doi.org/10.1021/bi201284u
    """

    number = (2, 2, 5)
    name = "Hyperbola"
    stable_id = "dn9rnjeg"
    param_names = ("d", "b")
    param_conditions = (HyperbolaParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, b: float) -> float:
        """Evaluate the function as ``(x - c)*(1 + d)/((x + 1) + d)``.

        ``x + 1`` is exact next to the lower bound, so the distance to the pole keeps full precision for a tiny ``d``,
        where ``1 + w*x`` would lose digits to cancellation.
        """
        return (x - c) * (1.0 + d) / ((x + 1.0) + d)

    def interval_bounds(self, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[-1, b]``."""
        return (-1.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes, from a function that is almost a line to one with its pole next to the interval.

        - Extremely close to a line: ``d`` from 2^25 to 2^35, and ``b`` from 2^-10 to 2^4.
        - Very close to a line: ``d`` from 2^24 to 2^25 in fine steps, and ``b`` from 2^-10 to 2^-2.
        - A gentle curve: ``d`` from 1 to 2^24, and ``b`` from 2^-10 to 2^4.
        - Next to the pole, or nearly flat: ``d`` from 2^-40 to 1, and ``b`` from 1 to 2^40.

        The presentation's `notes` say why ``d`` has an upper limit, and why 1 recipe takes fine steps of ``d``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 25.0, 35.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", -10.0, 4.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The function can hardly be told apart from a line. These test problems are among the easiest of "
                    "the catalog. The intervals stay narrow to keep the test problems easy, and even narrower "
                    "intervals would hardly make them easier."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 24.0, 25.0, 0.1, ParamNotation.POW2),
                    ParamAxis("b", -10.0, -2.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=200,
                summary=(
                    "The function is very close to a line, and its slight curve makes the test problems only a little "
                    "harder. The intervals stay narrow to keep the test problems easy, and even narrower intervals "
                    "would hardly make them easier."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 0.0, 24.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", -10.0, 4.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The function is a gentle curve, from nearly a line to a visible bend. The stronger the bend, the "
                    "harder the test problems. The intervals stay narrow to keep the test problems easy, and even "
                    "narrower intervals would hardly make them easier."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -40.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The pole lies close to the lower bound, up to extremely close, and the interval reaches up to "
                    "extremely far into the flat part. Wider intervals are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = HyperbolaParamConditions
        if not d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.POLE_LIES_LEFT_OF_INTERVAL)
        elif not b > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 1.0, "b": 8.0}, x=2.0, c=0.0, expected=1.0),  # w = 1/2
        FormulaTestCase.value(params={"d": 1.0, "b": 8.0}, x=-1.0, c=0.0, expected=-2.0),
        FormulaTestCase.value(params={"d": 1.0, "b": 8.0}, x=0.5, c=0.5, expected=0.0),  # c moves the root to 0.5
        FormulaTestCase.value(params={"d": 1.0, "b": 8.0}, x=2.0, c=0.5, expected=0.75),  # c leaves the pole in place
        FormulaTestCase.value(params={"d": 2.0**-40, "b": 8.0}, x=-1.0, c=0.0, expected=-1.0 - 2.0**40),
        FormulaTestCase.invalid(params={"d": 0.0, "b": 8.0}),  # the pole on the lower bound
        FormulaTestCase.invalid(params={"d": 1.0, "b": 0.0}),  # the root on the upper bound
        FormulaTestCase.interval_bounds(params={"d": 1.0, "b": 8.0}, expected=(-1.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class HyperbolaPresentation(FormulaPresentation, formula=Hyperbola):
    """This class declares what a reader sees of `Hyperbola`."""

    param_presentations = (
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                "The distance from the pole to the lower bound. The larger it is, the more the function looks like a "
                "line."
            ),
        ),
        ParamPresentation(
            "b",
            latex_symbol="b",
            meaning=r"The upper bound of the interval. At $\c = 0$, the root lies at 0, at a distance of 1 from the "
            "lower bound.",
        ),
    )
    definitions = ((r"\tmp{w}", r"\frac{1}{1 + \param{d}}"),)
    expression = r"\frac{\x - \c}{1 + \tmp{w} \x}"
    interval = r"[-1, \param{b}]"
    summary = (
        "A line that levels off, with a pole left of the lower bound. The Michaelis-Menten equation of enzyme kinetics "
        r"has this form. For a tiny $\tmp{w}$, the function is nearly a line."
    )
    notes = (
        r"The root lies at $\x = \c$. The pole stays in place for every $\c$, at $\x = -(1 + \param{d})$, so it never "
        "enters the interval.",
        r"$f$ is computed as $$\frac{(\x - \c) (1 + \param{d})}{(\x + 1) + \param{d}},$$ which keeps full precision "
        r"next to the pole, also for a tiny $\param{d}$.",
        r"The recipes stop at $\param{d} = 2^{35}$, because most test problems beyond it are left out as straight "
        r"lines.",
        r"As $\param{d}$ grows from about $2^{23}$ to $2^{26}$ times the width of the interval, the test problems "
        r"become as easy as those of a straight line, so 1 recipe covers the middle of that narrow range in fine "
        r"steps.",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the root along the x-axis, and leaves the pole in place.")
