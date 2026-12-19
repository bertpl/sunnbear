"""This module declares what a reader sees of `normal_cdf`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import normal_cdf

NORMAL_CDF_PRESENTATION = SharedFunctionPresentation(
    name="Normal CDF",
    group=SharedFunctionGroup.PROBABILITY_DISTRIBUTIONS,
    function=normal_cdf,
    command=r"\normalcdf",
    argument_symbols=(r"\x",),
    katex_macro=SharedFunctionPresentation.symbol_with_argument_latex(r"\Phi"),
    definition=r"\frac{1}{2} \operatorname{erfc}\left(-\frac{#1}{\sqrt{2}}\right)",
    summary=(
        r"The CDF of the standard normal distribution. It is written with $\operatorname{erfc}$, because "
        r"$\frac{1}{2} \left(1 + \operatorname{erf}\left(\frac{\x}{\sqrt{2}}\right)\right)$ loses its digits to "
        r"cancellation in the left tail. In float64, it rounds to 1 from $\x \approx 8.3$ on and underflows to 0 "
        r"below $\x \approx -38.5$."
    ),
    note=r"$\normalcdf{\x}$ is the cumulative distribution function of the standard normal distribution.",
)
