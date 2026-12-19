"""This module declares what a reader sees of `logistic`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import logistic

LOGISTIC_PRESENTATION = SharedFunctionPresentation(
    name="Logistic function",
    group=SharedFunctionGroup.PROBABILITY_DISTRIBUTIONS,
    function=logistic,
    command=r"\logistic",
    argument_symbols=(r"\x",),
    katex_macro=SharedFunctionPresentation.symbol_with_argument_latex(r"\sigma"),
    definition=r"\frac{1}{1 + e^{-#1}}",
    summary=(
        r"The CDF of the standard logistic distribution, and the inverse of the logit "
        r"$\ln\left(\frac{p}{1 - p}\right)$. It approaches 0 and 1 exponentially; in float64, it rounds to 1 from "
        r"$\x \approx 36.7$ on."
    ),
    note=r"$\logistic{\x}$ is the logistic function, the CDF of the standard logistic distribution.",
)
