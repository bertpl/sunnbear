"""This module declares the built-in config of `LZ1`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import LZ1


class LZ1ConfigsDeclaration(SolverConfigsDeclaration):
    """`LZ1ConfigsDeclaration` declares `LZ1`'s only config, named ``lz1``.

    It is a secondary config. It is not core because the config of `LZ4` already represents the algorithms LZ1 to LZ4
    of Le (1985) among the core configs.
    """

    configs = (
        SolverConfig(
            solver_cls=LZ1,
            role=SolverRole.BUILTIN_SECONDARY,
        ),
    )
