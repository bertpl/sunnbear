"""This module declares what a reader sees of `smooth_uniform_noise`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import smooth_uniform_noise

SMOOTH_UNIFORM_NOISE_PRESENTATION = SharedFunctionPresentation(
    name="Smooth uniform noise",
    group=SharedFunctionGroup.NOISE,
    function=smooth_uniform_noise,
    command=r"\smoothuniformnoise",
    argument_symbols=(r"\x",),
    katex_macro=SharedFunctionPresentation.symbol_with_argument_latex("S"),
    # SharedFunctionPresentation has 1 `definition` field and, unlike FormulaPresentation, no `definitions` for helper
    # symbols, so the helpers i and t are defined at the end of the definition
    definition=(
        r"\centereduniformnoise{i} + \left(\centereduniformnoise{i + 1} - \centereduniformnoise{i}\right) "
        r"\left(3 t^2 - 2 t^3\right) \text{, with } i = \lfloor #1 \rfloor \text{ and } t = #1 - i"
    ),
    summary=(
        r"Noise that changes smoothly with $\x$. At every integer $i$ it takes the centered uniform noise's value "
        r"$\centereduniformnoise{i}$, and between 2 integers it runs monotonically from 1 noise value to the next, "
        r"with slope 0 at both integers. Its values lie within $[-1, 1]$, and its slope is continuous, while its "
        "curvature jumps at the integers."
    ),
)
