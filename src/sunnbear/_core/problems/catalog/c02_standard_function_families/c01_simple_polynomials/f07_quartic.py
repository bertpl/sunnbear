"""This formula is the quartic ``x + q*(x^2 - 1) + k*(x^3 - x) + r*(x^4 - x^2) + c``."""

from sunnbear._core.problems.core import (
    EffectOfC,
    Formula,
    FormulaParam,
    FormulaPresentation,
    FormulaTestCase,
    ParamAxis,
    ParamRecipe,
    ParamSubsetGrid,
)

# ``MAX_ABS_Q`` is the largest valid ``abs(q)``: at ``c = 0`` the function's value at ``x = 0`` is ``-q``, which then
# stays within twice the values at the bounds.
MAX_ABS_Q = 2.0


class Quartic(Formula):
    """`Quartic` is the polynomial ``x + q*(x^2 - 1) + k*(x^3 - x) + r*(x^4 - x^2) + c`` on ``[-1, 1]``.

    Each of the 3 parameters weighs a polynomial that is 0 at both bounds, so at ``c = 0`` the function passes through
    ``(-1, -1)`` and ``(1, 1)`` for every parameter tuple:

    - ``q`` weighs ``x^2 - 1``, so the function's value at ``x = 0`` is ``-q`` at ``c = 0``;
    - ``k`` weighs ``x^3 - x``, which is odd: above ``k = 1`` the slope at ``x = 0`` turns negative, and the function
      can have 3 roots;
    - ``r`` weighs ``x^4 - x^2``, which is also 0 at ``x = 0``, so ``r`` bends both halves of the interval without
      moving the value at 0. The quadratic coefficient of the function is ``q - r``.

    At ``r = 0`` the function is a cubic. 2 of its cases are other formulas of the category: ``r = 0, k = 0`` is
    `LinearPlusEvenPower` at ``p = 2`` and ``w = q``, and ``r = 0, q = 0`` is `LinearPlusOddPower` at ``p = 3`` and
    ``m = 1 - k``.

    ``(q, k, r)`` and ``(-q, k, -r)`` give mirror images of each other (``x`` to ``-x``, ``f`` to ``-f``, ``c`` to
    ``-c``), so the recipe holds only ``q >= 0``.

    ``c`` adds to the function value, so the values at the bounds are ``-1 + c`` and ``1 + c`` for every parameter
    tuple.
    """

    number = (2, 1, 7)
    name = "Quartic"
    params = (
        FormulaParam("q", latex_symbol="q", meaning=r"Minus the value at $\x = 0$ for $\c = 0$."),
        FormulaParam("k", latex_symbol="k", meaning=r"The weight of $\x^3 - \x$."),
        FormulaParam("r", latex_symbol="r", meaning=r"The weight of $\x^4 - \x^2$."),
    )
    presentation = FormulaPresentation(
        expression=(r"\x + \param{q} (\x^2 - 1) + \param{k} (\x^3 - \x) + \param{r} (\x^4 - \x^2) + \c"),
        interval="[-1, 1]",
        summary="A quartic whose 3 parameters set its shape, with 1 root or up to 3.",
        param_conditions=(r"$|\param{q}| \le 2$",),
    )
    effect_of_c = EffectOfC.SHIFTS_Y

    @staticmethod
    def parametrized_fun(x: float, c: float, q: float, k: float, r: float) -> float:
        """Evaluate ``x + q*(x^2 - 1) + k*(x^3 - x) + r*(x^4 - x^2) + c`` as ``x + (x^2 - 1)*(q + k*x + r*x^2) + c``."""
        return x + (x * x - 1.0) * (q + x * (k + r * x)) + c

    def interval_bounds(self, q: float, k: float, r: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``, which every parameter tuple shares."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of 250 triples of ``q`` from 0 to 2, and ``k`` and ``r`` from -4 to 4.

        ``q`` steps by 0.05, ``k`` and ``r`` by 0.1. Beyond about 200 triples, more triples bring the candidates'
        behavior only a little closer together: the triples spread over a space where neighboring candidates already
        behave much alike.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q", 0.0, MAX_ABS_Q, 0.05),
                    ParamAxis("k", -4.0, 4.0, 0.1),
                    ParamAxis("r", -4.0, 4.0, 0.1),
                ),
                n_tuples=250,
                summary=r"The triples of $\param{q}$ from 0 to 2, and of $\param{k}$ and $\param{r}$ from $-4$ to 4.",
            ),
        )

    def is_param_tuple_valid(self, q: float, k: float, r: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return abs(q) <= MAX_ABS_Q

    test_cases = (
        # 0.5 + (0.25 - 1)*(1 + 0.5 + 0.25)
        FormulaTestCase.value(params={"q": 1.0, "k": 1.0, "r": 1.0}, x=0.5, c=0.0, expected=-0.8125),
        FormulaTestCase.value(params={"q": 1.0, "k": 1.0, "r": 1.0}, x=0.5, c=0.25, expected=-0.5625),  # c shifts
        FormulaTestCase.value(params={"q": 1.5, "k": -2.0, "r": 3.0}, x=0.0, c=0.0, expected=-1.5),  # -q at x = 0
        FormulaTestCase.value(params={"q": 2.0, "k": 4.0, "r": -4.0}, x=1.0, c=0.0, expected=1.0),  # through (1, 1)
        FormulaTestCase.value(params={"q": 2.0, "k": 4.0, "r": -4.0}, x=-1.0, c=0.0, expected=-1.0),  # and (-1, -1)
        FormulaTestCase.invalid(params={"q": 2.5, "k": 0.0, "r": 0.0}),
        FormulaTestCase.invalid(params={"q": -2.5, "k": 0.0, "r": 0.0}),
        FormulaTestCase.interval_bounds(params={"q": 1.0, "k": 1.0, "r": 1.0}, expected=(-1.0, 1.0)),
    )
