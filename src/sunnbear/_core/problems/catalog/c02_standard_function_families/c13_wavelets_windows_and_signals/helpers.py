r"""This module holds texts that the presentations of the Daubechies D4 scaling function and wavelet share.

The texts write the scaling function as ``\varphi`` and the coefficients of its refinement equation as ``h_k``. The
definition of the Daubechies D4 wavelet in its presentation uses both symbols.
"""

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
