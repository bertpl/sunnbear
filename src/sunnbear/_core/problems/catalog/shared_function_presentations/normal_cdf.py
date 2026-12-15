"""This module declares what a reader sees of `normal_cdf`."""

from sunnbear._core.problems.presentation import SharedFunctionPresentation
from sunnbear._core.utils.math_functions import normal_cdf

NORMAL_CDF_PRESENTATION = SharedFunctionPresentation(
    name="Normal CDF",
    function=normal_cdf,
    command=r"\normalcdf",
    argument_symbols=(r"\x",),
    # \mathopen{} and \mathclose{} remove the space that \left and \right would add outside the parentheses
    katex_macro=r"\Phi\mathopen{}\left(#1\right)\mathclose{}",
    definition=r"\frac{1}{2} \operatorname{erfc}\left(-\frac{#1}{\sqrt{2}}\right)",
    summary="The cumulative distribution function of the standard normal distribution, which rises from 0 to 1.",
    note=r"$\normalcdf{\x}$ is the cumulative distribution function of the standard normal distribution.",
)
