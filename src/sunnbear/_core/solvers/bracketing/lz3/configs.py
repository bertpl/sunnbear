"""This module declares the built-in config of `LZ3`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import LZ3


class LZ3ConfigsDeclaration(SolverConfigsDeclaration):
    """`LZ3ConfigsDeclaration` declares `LZ3`'s only config, named ``lz3``."""

    configs = (
        SolverConfig(
            solver_cls=LZ3,
            role=SolverRole.BUILTIN_SECONDARY,
        ),
    )
