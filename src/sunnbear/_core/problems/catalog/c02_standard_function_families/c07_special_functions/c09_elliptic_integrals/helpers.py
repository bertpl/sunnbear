"""This module holds what the formulas of the complete elliptic integrals share: texts on how ``c`` moves x, and E(1/2).

The functions depend on the parameter ``m``, whose domain ends at 1. ``u`` is the value of ``m`` at which the formula
evaluates the function for a given ``x`` and ``c``, and the root at ``c = 0`` is ``1 - d``.
"""

import math

# This is E(1/2), the value of the complete elliptic integral of the 2nd kind at m = 1/2. The formulas' test cases use
# it.
E_AT_ONE_HALF = math.pi**1.5 / math.gamma(0.25) ** 2 + math.gamma(0.25) ** 2 / (8.0 * math.sqrt(math.pi))

# This is the LaTeX of u, as `distance_from_one_and_offset_from_root` computes it for a root at distance -d from 1.
POSITION_IN_DOMAIN_UP_TO_1_LATEX = (
    r"\begin{cases} 1 - \frac{\param{d}}{\param{d} - \c} (1 - \x) & \text{for}\: \c < 0 \\ \x - \c & "
    r"\text{for}\: \c \ge 0 \end{cases}"
)

COMPLEMENTARY_PARAMETER_AND_OFFSET_NOTE = (
    r"The formula computes $1 - \tmp{u}$, not $\tmp{u}$, so that it keeps full precision next to $\tmp{u} = 1$. It "
    r"uses the exact value of $1 - \param{d} + \c$ to compute the offset of $\x$ from the root, so that at most 1 "
    r"float of $\x$ around the root gives an offset of 0."
)
