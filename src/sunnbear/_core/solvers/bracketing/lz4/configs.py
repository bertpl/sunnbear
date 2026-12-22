"""This module declares the built-in config of `LZ4`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import LZ4


class LZ4ConfigsDeclaration(SolverConfigsDeclaration):
    """`LZ4ConfigsDeclaration` declares `LZ4`'s only config, named ``lz4``.

    It is a core config, and the only core config whose steps use estimated derivatives of the function.
    """

    configs = (
        SolverConfig(
            solver_cls=LZ4,
            role=SolverRole.BUILTIN_CORE,
        ),
    )
