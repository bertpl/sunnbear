"""This category holds the sinc function and the kernels related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_normalized_sinc_function, f02_dirichlet_kernel


class SincFunctionAndRelatedKernels(FormulaCategory):
    """`SincFunctionAndRelatedKernels` is the category of the sinc function and the kernels related to it."""

    number = (2, 7, 1)
    name = "Sinc function and related kernels"
    description = (
        r"The normalized sinc function $\frac{\sin(\pi \x)}{\pi \x}$, whose lobes between its zeros at the nonzero "
        r"integers shrink as $\frac{1}{\x}$, and whose maximum, 1 at $\x = 0$, is flat; and the Dirichlet kernel, its "
        r"periodic counterpart, a row of equal peaks with low waves between them."
    )
