"""This module declares the built-in config of `LZ4`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import LZ4


class LZ4ConfigsDeclaration(SolverConfigsDeclaration):
    """`LZ4ConfigsDeclaration` declares `LZ4`'s only config, named ``lz4``.

    It is a core config, the only one whose steps use estimated derivatives of the function. It also represents Le's
    other algorithms, `LZ1`, `LZ2` and `LZ3`, whose configs are secondary.
    """

    configs = (
        SolverConfig(
            solver_cls=LZ4,
            role=SolverRole.BUILTIN_CORE,
        ),
    )
