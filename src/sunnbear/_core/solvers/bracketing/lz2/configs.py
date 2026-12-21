"""This module declares the built-in config of `LZ2`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import LZ2


class LZ2ConfigsDeclaration(SolverConfigsDeclaration):
    """`LZ2ConfigsDeclaration` declares `LZ2`'s only config, named ``lz2``."""

    configs = (
        SolverConfig(
            solver_cls=LZ2,
            role=SolverRole.BUILTIN_SECONDARY,
        ),
    )
