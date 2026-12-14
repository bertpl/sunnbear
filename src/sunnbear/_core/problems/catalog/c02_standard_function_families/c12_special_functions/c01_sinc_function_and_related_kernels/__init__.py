"""This category holds the sinc function and the kernels built from it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_normalized_sinc_function


class SincFunctionAndRelatedKernels(FormulaCategory):
    """`SincFunctionAndRelatedKernels` is the category of the sinc function and the kernels built from it."""

    number = (2, 12, 1)
    name = "Sinc function and related kernels"
    description = (
        r"The normalized sinc function $\frac{\sin(\pi \x)}{\pi \x}$, whose lobes between its zeros at the nonzero "
        r"integers shrink as $\frac{1}{\x}$, and whose maximum, 1 at $\x = 0$, is flat."
    )
