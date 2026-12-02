"""This module holds what the simple polynomial formulas share: their parameters' validity rules and their recipes.

The formulas on ``[-1, 1]`` with a weight ``w`` build their recipes with `weight_recipes`, so they sweep the same
weights; the formulas with a slope ``m`` build them with `slope_recipes`, so they sweep the same slopes.
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamProductGrid, ParamRecipe

# No recipe of the category uses a power above this value.
HIGHEST_POWER = 10


def is_valid_power(p: float, lowest_power: int) -> bool:
    """Return whether `p` is an integer of at least `lowest_power` with the same parity as `lowest_power`."""
    if p != int(p):
        return False
    else:
        return p >= lowest_power and (int(p) - lowest_power) % 2 == 0


def is_valid_term_count(n: float) -> bool:
    """Return whether `n` is an integer of at least 2, the smallest number of terms of a sum."""
    return n == int(n) and n >= 2


def power_axis(lowest_power: int) -> ParamAxis:
    """Return the axis of the powers ``p`` from `lowest_power` in steps of 2, up to `HIGHEST_POWER` at most."""
    highest_power = HIGHEST_POWER - (HIGHEST_POWER - lowest_power) % 2
    return ParamAxis("p", float(lowest_power), float(highest_power), 2.0)


def term_count_axis(lowest_power: int) -> ParamAxis:
    """Return the axis of the numbers of terms ``n`` of a sum of every 2nd power from `lowest_power`.

    The axis runs from 2 terms to the largest number of terms whose highest power is `HIGHEST_POWER` at most.
    """
    highest_term_count = (HIGHEST_POWER - lowest_power) // 2 + 1
    return ParamAxis("n", 2.0, float(highest_term_count), 1.0)


def decimal_axis_text(axis: ParamAxis) -> str:
    r"""Return a decimal `axis`'s values as a recipe's summary names them, such as "$\param{p}$ from 2 to 10".

    The text names the step only where it is not 1, as in "$\param{p}$ from 3 to 9 in steps of 2".

    The axis must use the ``ParamNotation.DECIMAL`` notation: for a power notation, the text would name the exponents
    as the values.
    """
    text = r"$\param{" + axis.param_name + "}$" + f" from {axis.start:g} to {axis.stop:g}"
    if axis.step != 1.0:
        text += f" in steps of {axis.step:g}"
    return text


def weight_recipes(first_axis: ParamAxis) -> tuple[ParamRecipe, ...]:
    """Return the recipes of a formula whose parameters are that of `first_axis` and a weight ``w``.

    The recipes combine every value of `first_axis` with 2 sets of weights ``w``:

    - from 10^-3 to 10^3, with the exponent in steps of 0.2;
    - from 10^-9 to 10^-3.5, with the exponent in steps of 0.5. At these small weights the function is nearly linear
      and neighboring weights give candidates that behave more alike than at larger weights, so a coarser step
      suffices. Below 10^-9, a smaller weight no longer changes how many evaluations the solvers need.
    """
    main_weight_axis = ParamAxis("w", -3.0, 3.0, 0.2, ParamNotation.POW10)
    small_weight_axis = ParamAxis("w", -9.0, -3.5, 0.5, ParamNotation.POW10)
    first_axis_text = decimal_axis_text(first_axis)
    return (
        ParamProductGrid(
            axes=(first_axis, main_weight_axis),
            summary="The sweep of " + first_axis_text + r", combined with $\param{w}$ from $10^{-3}$ to $10^{3}$.",
        ),
        ParamProductGrid(
            axes=(first_axis, small_weight_axis),
            summary=(
                "The sweep of "
                + first_axis_text
                + r", combined with $\param{w}$ from $10^{-9}$ to $10^{-3.5}$, where the function is nearly linear, "
                + "in coarser steps."
            ),
        ),
    )


def slope_recipes(first_axis: ParamAxis) -> tuple[ParamRecipe, ...]:
    """Return the recipes of a formula whose parameters are that of `first_axis` and a slope ``m``.

    The recipes combine every value of `first_axis` with 3 sets of slopes ``m``, of which the positive and the
    negative slopes have the same sizes:

    - from 10^-3 to 10^1, with the exponent in steps of 0.2;
    - 0;
    - from -10^-3 to -10^1, with the exponent in steps of 0.2.

    The recipes leave out no slope for giving a function that another candidate gives too, such as ``m = 1``, at
    which the function is the line ``x + c`` of `Linear`: the selection of a benchmark suite's test problems drops
    candidates that resemble each other.
    """
    positive_slope_axis = ParamAxis("m", -3.0, 1.0, 0.2, ParamNotation.POW10)
    zero_slope_axis = ParamAxis("m", 0.0, 0.0, 1.0)
    negative_slope_axis = ParamAxis("m", -3.0, 1.0, 0.2, ParamNotation.NEG_POW10)
    first_axis_text = decimal_axis_text(first_axis)
    return (
        ParamProductGrid(
            axes=(first_axis, positive_slope_axis),
            summary="The sweep of " + first_axis_text + r", combined with $\param{m}$ from $10^{-3}$ to 10.",
        ),
        ParamProductGrid(
            axes=(first_axis, zero_slope_axis),
            summary="The sweep of " + first_axis_text + r" at $\param{m} = 0$.",
        ),
        ParamProductGrid(
            axes=(first_axis, negative_slope_axis),
            summary="The sweep of " + first_axis_text + r", combined with $\param{m}$ from $-10^{-3}$ to $-10$.",
        ),
    )
