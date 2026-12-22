"""This module declares the built-in config of `LZ3`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import LZ3


class LZ3ConfigsDeclaration(SolverConfigsDeclaration):
    """`LZ3ConfigsDeclaration` declares `LZ3`'s only config, named ``lz3``.

    It is a secondary config. It is not core because the config of `LZ4` already represents the algorithms LZ1 to LZ4
    of Le (1985) among the core configs.
    """

    configs = (
        SolverConfig(
            solver_cls=LZ3,
            role=SolverRole.BUILTIN_SECONDARY,
        ),
    )
