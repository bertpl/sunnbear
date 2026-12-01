"""This module declares the built-in configs of `TOMS748`, 1 per value of ``k``."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import TOMS748


class TOMS748ConfigsDeclaration(SolverConfigsDeclaration):
    """`TOMS748ConfigsDeclaration` declares the configs of `TOMS748`, 1 per value of ``k``.

    - ``toms748[k=1]``, the core config: the paper's Algorithm 4.1;
    - ``toms748[k=2]``, a secondary config: the paper's Algorithm 4.2.

    Section V.b of ``SOLVER_IMPLEMENTATIONS.md``, in the package `sunnbear._core.solvers`, gives the reasons for the
    configs' roles.
    """

    configs = (
        SolverConfig(
            solver_cls=TOMS748,
            role=SolverRole.BUILTIN_CORE,
            solver_kwargs={"k": 1},
            readable_name="TOMS 748 (k=1)",
            core_short_name="TOMS 748",
            summary=(
                "Algorithm 4.1 of Alefeld, Potra and Shi (1995), the case $k = 1$ of its Algorithm 5.7, as the "
                "article states it."
            ),
        ),
        SolverConfig(
            solver_cls=TOMS748,
            role=SolverRole.BUILTIN_SECONDARY,
            solver_kwargs={"k": 2},
            readable_name="TOMS 748 (k=2)",
            summary=(
                "Algorithm 4.2 of Alefeld, Potra and Shi (1995), the case $k = 2$ of its Algorithm 5.7, as the "
                "article states it."
            ),
        ),
    )
