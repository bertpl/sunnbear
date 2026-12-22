"""This module declares the built-in config of `LZ2`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import LZ2


class LZ2ConfigsDeclaration(SolverConfigsDeclaration):
    """`LZ2ConfigsDeclaration` declares `LZ2`'s only config, named ``lz2``.

    It is a secondary config. It is not core because the config of `LZ4` already represents the algorithms LZ1 to LZ4
    of Le (1985) among the core configs.
    """

    configs = (
        SolverConfig(
            solver_cls=LZ2,
            role=SolverRole.BUILTIN_SECONDARY,
        ),
    )
