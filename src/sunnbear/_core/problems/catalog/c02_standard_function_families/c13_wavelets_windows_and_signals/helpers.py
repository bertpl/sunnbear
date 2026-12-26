r"""This module holds a limit of the upper bound, and shared texts of presentations, each used by 2 formulas.

The Ricker and Morlet wavelets share the limit. The Daubechies D4 scaling function and wavelet share the texts, which
write the scaling function as ``\varphi`` and the coefficients of its refinement equation as ``h_k``. The definition of
the Daubechies D4 wavelet in its presentation uses both symbols.
"""

import math

from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES

# At the level 0, the Ricker and Morlet wavelets fade as ``exp(-b^2/2)`` toward the upper bound ``b``. Some solvers
# square f, so this factor stays above 10 to the power ``-HIGHEST_N_DECADES_OF_FUNCTION_VALUES/2``. The limit of ``b``
# that follows is rounded down to a whole number.
HIGHEST_RICKER_OR_MORLET_B_AT_LEVEL_0 = math.floor(math.sqrt(HIGHEST_N_DECADES_OF_FUNCTION_VALUES * math.log(10.0)))

SCALING_FUNCTION_NOTE = (
    r"$\varphi$ is the Daubechies D4 scaling function. It is the continuous function that is 0 outside $[0, 3]$ and "
    r"solves the refinement equation $$\varphi(\x) = \sum_{k=0}^{3} h_k \varphi(2 \x - k), \quad "
    r"h_0 = \frac{1 + \sqrt{3}}{4}, \; h_1 = \frac{3 + \sqrt{3}}{4}, \; h_2 = \frac{3 - \sqrt{3}}{4}, \; "
    r"h_3 = \frac{1 - \sqrt{3}}{4},$$ scaled so that $\varphi(1) = \frac{1 + \sqrt{3}}{2}$."
)

SCALING_FUNCTION_EVALUATION_NOTE = (
    r"$\varphi$ has no closed form. The formula applies the refinement equation once per binary digit of the argument, "
    r"until it reaches the known values $\varphi(1)$ and $\varphi(2)$. A floating-point number has finitely many "
    r"digits, so these steps give $\varphi$ up to rounding errors, with no approximation."
)
