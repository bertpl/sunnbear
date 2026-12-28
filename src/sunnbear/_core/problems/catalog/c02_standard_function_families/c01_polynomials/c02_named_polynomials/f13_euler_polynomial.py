"""This formula is the Euler polynomial with ``x`` shifted by ``c``, ``E_n(x - c)``, scaled to waves of height 1."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    offset_from_root,
    scaled_euler_polynomial,
)

from .helpers import is_valid_degree


class EulerPolynomialParamConditions(ParamConditionsEnum):
    """`EulerPolynomialParamConditions` holds the conditions on the parameters of `EulerPolynomial`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = (
        r"$\param{n}$ is an integer of at least 2, because the function is a straight line for $\param{n} = 1$"
    )
    INTERVAL_HOLDS_MIDDLE_OF_WAVES = (
        r"$\param{a} \le 1/2 < \param{b}$, so that the interval holds the middle of the waves"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f$ has opposite signs at $\param{a}$ and $\param{b}$, for $\c = 0$, so that it changes sign an odd number "
        "of times in the interval"
    )
    VALUES_AT_BOUNDS_ARE_SQUARABLE = (
        r"$|f| \le 10^{150}$ at $\param{a}$ and $\param{b}$, for $\c = 0$, because some solvers square the function's "
        "values"
    )


class EulerPolynomial(Formula):
    """`EulerPolynomial` is ``E_n(x - c)*pi^(n+1)/(4*n!)`` on ``[a, b]``, with ``E_n`` the Euler polynomial.

    In the middle, around ``u = 1/2`` with ``u = x - c``, ``E_n(u)`` is close to a sine wave with the amplitude
    ``4*n!/pi^(n+1)``. The formula divides by that amplitude, so its waves are about 1 high for every degree. Beyond the
    outermost roots, the function grows as ``|u|^n``.

    ``E_n(1 - u) = (-1)^n*E_n(u)``, so the roots lie symmetrically around 1/2:

    - for an odd ``n``, 1/2 is a root, and the other roots lie close to half-integers, such as 3/2;
    - for an even ``n``, 0 and 1 are roots, and the other roots lie close to whole numbers.

    Except for the outermost ones, the roots come extremely close to these numbers as the degree rises.

    Every root is a simple root, except the 2 outermost roots of ``E_5``, ``(1 - sqrt(5))/2`` and ``(1 + sqrt(5))/2``,
    which are double roots. The function touches 0 there without changing its sign.

    - ``n`` is the degree, an integer of at least 2. The function has about 1 more root per 4 degrees. Its accuracy is
      verified up to degree 513.
    - ``a`` and ``b`` are the bounds of the interval, with ``a <= 1/2 < b``. A tuple is valid only when the function has
      opposite signs there, and is at most 10^150 in magnitude.

    ``c`` shifts x, so every root moves by ``c``.

    References:
        - NIST Digital Library of Mathematical Functions, §24.2(ii), for the definition. https://dlmf.nist.gov/24.2
        - NIST Digital Library of Mathematical Functions, §24.4(i) and §24.4(ii), for the difference equation and the
          symmetry. https://dlmf.nist.gov/24.4
        - NIST Digital Library of Mathematical Functions, §24.8(i), for the Fourier series. https://dlmf.nist.gov/24.8
        - NIST Digital Library of Mathematical Functions, §24.12(ii) and §24.12(iv), for the real zeros and the
          multiple zeros. https://dlmf.nist.gov/24.12
    """

    number = (2, 1, 2, 13)
    name = "Euler polynomial"
    stable_id = "cwymkzwo"
    param_names = ("n", "a", "b")
    param_conditions = (EulerPolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, a: float, b: float) -> float:
        """Evaluate ``E_n(u)*pi^(n+1)/(4*n!)`` at ``u = x - c``, with full precision next to the root at 1/2."""
        return scaled_euler_polynomial(x - c, offset_from_root(x, c, 0.5), int(n))

    def interval_bounds(self, n: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the waves, high degrees, and intervals that reach far beyond the roots.

        - The waves: ``n`` from 4 to 128, ``a`` from -19.5 to 0.5 and ``b`` from 0.5 to 20.5.
        - High degrees: the odd ``n`` from 129 to 513, with ``a`` from -100 to 0 and ``b`` from 1 to 101. The bounds are
          whole numbers, because the roots of an odd degree lie next to half-integers.
        - Far beyond the roots: ``n`` from 2 to 32, ``a`` from -1.5 to 0.5 and ``b`` from 2^3 to 2^30.

        The roots lie close to integers or half-integers, and a bound extremely close to a root gives a test problem
        that validation rejects. In the 2 recipes with both odd and even degrees, ``a`` therefore takes steps of 0.2, as
        does ``b`` in the 1st of them, so that 4 of 5 of these values are neither integers nor half-integers.

        `check_param_tuple_validity` drops the tuples whose function has the same sign at both bounds, or is too large
        at one of them.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 2.0, 7.0, 0.1, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("a", -19.5, 0.5, 0.2),
                    ParamAxis("b", 0.5, 20.5, 0.2),
                ),
                n_tuples=500,
                summary=(
                    "The interval holds from 1 to many roots on the waves in the middle. In some test problems, it "
                    "holds all roots and a part beyond them, where the function grows fast. The bounds lie on both "
                    "sides of 1/2, the middle of the waves, up to equally far from it."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 7.0, 9.0, 0.1, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("a", -100.0, 0.0, 1.0),
                    ParamAxis("b", 1.0, 101.0, 1.0),
                ),
                n_tuples=150,
                summary=(
                    "The degree is high, so the function has many waves. In some test problems, the interval holds all "
                    "of them and a part beyond them, where the function grows extremely fast. The bounds lie on both "
                    "sides of 1/2, the middle of the waves, up to equally far from it."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 5.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("a", -1.5, 0.5, 0.2),
                    ParamAxis("b", 3.0, 30.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=270,
                summary=(
                    r"The degree is low, and the interval reaches far beyond the roots, where the function grows like "
                    r"a power of $\x$. The further it reaches, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = EulerPolynomialParamConditions
        if not is_valid_degree(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        elif not a <= 0.5 < b:
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_HOLDS_MIDDLE_OF_WAVES)
        elif not self._has_opposite_signs_at_bounds(n, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        elif not max(abs(self.parametrized_fun(x, 0.0, n, a, b)) for x in (a, b)) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.VALUES_AT_BOUNDS_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    # E_2(u) = u^2 - u, times pi^3/8, and E_3(u) = u^3 - 1.5*u^2 + 0.25, times pi^4/24
    test_cases = (
        FormulaTestCase.value(params={"n": 2.0, "a": 0.5, "b": 2.5}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"n": 2.0, "a": 0.5, "b": 2.5}, x=2.0, c=0.0, expected=2.0 * math.pi**3 / 8.0),
        # c shifts x to u = 2
        FormulaTestCase.value(params={"n": 2.0, "a": 0.5, "b": 2.5}, x=2.25, c=0.25, expected=2.0 * math.pi**3 / 8.0),
        # far beyond the roots
        FormulaTestCase.value(params={"n": 2.0, "a": 0.5, "b": 8.0}, x=8.0, c=0.0, expected=56.0 * math.pi**3 / 8.0),
        FormulaTestCase.value(params={"n": 3.0, "a": -1.5, "b": 3.0}, x=0.5, c=0.0, expected=0.0),
        # below the middle
        FormulaTestCase.value(params={"n": 3.0, "a": -1.5, "b": 3.0}, x=0.0, c=0.0, expected=0.25 * math.pi**4 / 24.0),
        # several whole steps above the middle
        FormulaTestCase.value(params={"n": 3.0, "a": -1.5, "b": 3.0}, x=3.0, c=0.0, expected=13.75 * math.pi**4 / 24.0),
        FormulaTestCase.invalid(params={"n": 2.5, "a": -1.5, "b": 3.0}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 1.0, "a": -1.5, "b": 3.0}),  # degree 1, a straight line
        FormulaTestCase.invalid(params={"n": 2.0, "a": 0.75, "b": 2.5}),  # lower bound above 1/2
        FormulaTestCase.invalid(params={"n": 2.0, "a": -1.0, "b": 0.5}),  # upper bound at 1/2
        FormulaTestCase.invalid(params={"n": 2.0, "a": -1.0, "b": 2.5}),  # both roots in the interval
        FormulaTestCase.invalid(params={"n": 32.0, "a": 0.5, "b": 2.0**30}),  # f too large at the upper bound
        FormulaTestCase.invalid(params={"n": 33.0, "a": -(2.0**30), "b": 1.0}),  # f too large at the lower bound
        FormulaTestCase.interval_bounds(params={"n": 3.0, "a": -1.5, "b": 3.0}, expected=(-1.5, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class EulerPolynomialPresentation(FormulaPresentation, formula=EulerPolynomial):
    """This class declares what a reader sees of `EulerPolynomial`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning="The degree. A higher degree has more roots, about 1 more per 4 degrees.",
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = r"\frac{\pi^{\param{n} + 1}}{4 \cdot \param{n}!} E_{\param{n}}(\x - \c)"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Euler polynomial, scaled to waves that are about 1 high. It is close to a sine wave between its outermost "
        r"roots, and grows like a power of $\x$ beyond them."
    )
    notes = (
        r"The constant factor is 1 divided by the amplitude of the leading term of the Fourier series of "
        r"$E_{\param{n}}(\x)$ on $[0, 1]$, so that the waves are about 1 high for every degree.",
        every_root_moves_by_c_note(),
        r"For an even $\param{n}$, $E_{\param{n}}$ is symmetric about $\x = 1/2$. Its roots include 0 and 1, and the "
        r"other roots lie close to whole numbers.",
        r"For an odd $\param{n}$, $E_{\param{n}}$ is antisymmetric about $\x = 1/2$. Its roots include $1/2$, and the "
        r"other roots lie close to half-integers, such as $3/2$.",
        r"Except for the outermost ones, the roots come extremely close to these whole numbers or half-integers as the "
        r"degree rises.",
        r"Every root is a simple root, except the 2 outermost roots of $E_5$, $(1 \pm \sqrt{5})/2$. At these double "
        r"roots, the function touches 0 without changing its sign.",
        r"The powers of $\x$ in $E_{\param{n}}(\x)$ cancel each other at a high degree. The function is therefore "
        r"computed from a Taylor series about a root for $0 \le \x \le 1$, and from there in steps of 1, with "
        r"$E_{\param{n}}(\x + 1) = 2 \x^{\param{n}} - E_{\param{n}}(\x)$. Far outside the waves, where the powers "
        r"hardly cancel, it is computed as their sum.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
