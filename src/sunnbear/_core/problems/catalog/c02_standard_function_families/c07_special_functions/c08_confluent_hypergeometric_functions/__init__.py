"""This category holds the confluent hypergeometric functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_kummer_function_m, f02_tricomi_function_u, f03_whittaker_function_m, f04_whittaker_function_w


class ConfluentHypergeometricFunctions(FormulaCategory):
    """`ConfluentHypergeometricFunctions` is the category of the confluent hypergeometric functions."""

    number = (2, 7, 8)
    name = "Confluent hypergeometric functions"
    description = (
        r"The confluent hypergeometric functions of Kummer, Tricomi and Whittaker, which can all have many waves. "
        r"Kummer's $M$ grows like an exponential on the right, and in general behaves like a power on the left. "
        r"Tricomi's $U$ has a singularity at $\x = 0$, and behaves like a power for a large $\x$. The Whittaker "
        r"function $M_{\kappa,\mu}$ starts at 0 like a power of $\x$ and then in general grows like an exponential. "
        r"The Whittaker function $W_{\kappa,\mu}$ in general has a pole or an infinite slope at $\x = 0$, and falls "
        "to 0 like an exponential."
    )
