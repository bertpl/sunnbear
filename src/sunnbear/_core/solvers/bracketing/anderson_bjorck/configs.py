"""This module declares the built-in config of `AndersonBjorck`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import AndersonBjorck


class AndersonBjorckConfigsDeclaration(SolverConfigsDeclaration):
    """`AndersonBjorckConfigsDeclaration` declares `AndersonBjorck`'s only config, named ``anderson_bjorck``.

    It is a core config, beside that of `Illinois`, which belongs to the same modified regula falsi family. `Illinois`
    halves a kept function value, while `AndersonBjorck` scales it by the progress of the last step, so their evaluation
    counts differ strongly on difficult test problems.
    """

    configs = (
        SolverConfig(
            solver_cls=AndersonBjorck,
            role=SolverRole.BUILTIN_CORE,
        ),
    )
