"""This module declares what a reader sees of `log_scale_smooth_noise`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import log_scale_smooth_noise

LOG_SCALE_SMOOTH_NOISE_PRESENTATION = SharedFunctionPresentation(
    name="Log-scale smooth noise",
    group=SharedFunctionGroup.NOISE,
    function=log_scale_smooth_noise,
    command=r"\logscalesmoothnoise",
    argument_symbols=(r"\x", "s"),
    # \mathopen{} and \mathclose{} remove the space that \left and \right would add outside the parentheses
    katex_macro=r"S_{\log}\mathopen{}\left(#1, #2\right)\mathclose{}",
    definition=(
        r"\begin{cases} \smoothuniformnoise{#2 \log_2(|#1|)} & \text{if } #1 \ne 0 \\ 0 & \text{otherwise} \end{cases}"
    ),
    summary=(
        r"The smooth uniform noise on a logarithmic scale of $\x$, with the frequency $s$: each time $|\x|$ halves, "
        r"the noise passes $s$ new noise values, so it looks alike at every scale around $\x = 0$. It is 0 at "
        r"$\x = 0$, where the logarithm is undefined; 0 is the middle of the noise's range. $s$ is at most $10^9$: "
        r"above that, float64 rounds $s \log_2(|\x|)$ too coarsely."
    ),
    note=(
        r"$\logscalesmoothnoise{\x}{s}$ depends only on $|\x|$, so the noise is the same on both sides of $\x = 0$. "
        r"Its noise values are fixed, so every test problem uses the same sequence of them, which $s$ stretches or "
        "compresses."
    ),
)
