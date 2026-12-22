"""This module declares the built-in config of `AndersonBjorck`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import AndersonBjorck


class AndersonBjorckConfigsDeclaration(SolverConfigsDeclaration):
    """`AndersonBjorckConfigsDeclaration` declares `AndersonBjorck`'s only config, named ``anderson_bjorck``.

    It is a core config, because its evaluation counts differ strongly from those of the `Illinois` config on difficult
    test problems.

    Both methods are modified regula falsi methods, which scale down the function value of an interval bound that they
    keep twice in a row. `Illinois` always halves that value, while the factor of `AndersonBjorck` depends on how much
    the last step reduced ``|f|``.
    """

    configs = (
        SolverConfig(
            solver_cls=AndersonBjorck,
            role=SolverRole.BUILTIN_CORE,
        ),
    )
