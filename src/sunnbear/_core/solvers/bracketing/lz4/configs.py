"""This module declares the built-in config of `LZ4`."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import LZ4


class LZ4ConfigsDeclaration(SolverConfigsDeclaration):
    """`LZ4ConfigsDeclaration` declares `LZ4`'s only config, named ``lz4``.

    It is a core config because its steps differ from those of every other core config: they use the first and second
    derivatives of ``f``, estimated from 3 function values.
    """

    configs = (
        SolverConfig(
            solver_cls=LZ4,
            role=SolverRole.BUILTIN_CORE,
        ),
    )
