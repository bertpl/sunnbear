"""This category holds the sinc function and the kernels related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_normalized_sinc_function, f02_dirichlet_kernel, f03_fejer_kernel, f04_lanczos_kernel


class SincFunctionAndRelatedKernels(FormulaCategory):
    """`SincFunctionAndRelatedKernels` is the category of the sinc function and the kernels related to it."""

    number = (2, 7, 1)
    name = "Sinc function and related kernels"
    description = (
        r"The normalized sinc function $\frac{\sin(\pi \x)}{\pi \x}$, whose lobes between its zeros at the nonzero "
        r"integers shrink as $\frac{1}{\x}$, and whose maximum, 1 at $\x = 0$, is flat. The Dirichlet kernel, the "
        "periodic counterpart of the sinc function: a row of equal peaks with small waves between them. The Fejér "
        "kernel, the square of the Dirichlet kernel, which touches 0 between its peaks without crossing it. The "
        "Lanczos kernel, a sinc function that fades out, and is exactly 0 from its end on."
    )
