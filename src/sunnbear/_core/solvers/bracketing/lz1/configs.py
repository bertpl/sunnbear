"""This module declares the built-in config of `LZ1`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import LZ1


class LZ1ConfigsDeclaration(SolverConfigsDeclaration):
    """`LZ1ConfigsDeclaration` declares `LZ1`'s only config, named ``lz1``."""

    configs = (
        SolverConfig(
            solver_cls=LZ1,
            role=SolverRole.BUILTIN_SECONDARY,
        ),
    )
