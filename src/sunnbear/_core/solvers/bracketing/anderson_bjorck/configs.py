"""This module declares the built-in config of `AndersonBjorck`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import AndersonBjorck


class AndersonBjorckConfigsDeclaration(SolverConfigsDeclaration):
    """`AndersonBjorckConfigsDeclaration` declares `AndersonBjorck`'s only config, named ``anderson_bjorck``.

    It is a core config, although the config of `Illinois`, another modified regula falsi method, is core too. Both
    methods scale down the function value of an interval bound that they keep twice in a row. `Illinois` always halves
    that value, while the factor of `AndersonBjorck` depends on how much the last step reduced ``|f|``, so their
    evaluation counts differ strongly on difficult test problems.
    """

    configs = (
        SolverConfig(
            solver_cls=AndersonBjorck,
            role=SolverRole.BUILTIN_CORE,
        ),
    )
