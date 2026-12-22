"""This module declares the built-in configs of `ZhangStage`, 1 per variant."""

from sunnbear._core.solvers.core import SolverConfig, SolverConfigsDeclaration, SolverRole

from .solver import ZhangStage
from .variant import ZhangStageVariant


class ZhangStageConfigsDeclaration(SolverConfigsDeclaration):
    """`ZhangStageConfigsDeclaration` declares the configs of `ZhangStage`, 1 per variant.

    Section V.h of ``SOLVER_IMPLEMENTATIONS.md``, in the package `sunnbear._core.solvers`, describes the configs and
    gives the reasons for their roles.
    """

    configs = (
        SolverConfig(
            solver_cls=ZhangStage,
            role=SolverRole.BUILTIN_SECONDARY,
            solver_kwargs={"variant": ZhangStageVariant.MIDPOINT_ONLY},
        ),
        SolverConfig(
            solver_cls=ZhangStage,
            role=SolverRole.BUILTIN_SECONDARY,
            solver_kwargs={"variant": ZhangStageVariant.BISECTION},
        ),
        SolverConfig(
            solver_cls=ZhangStage,
            role=SolverRole.BUILTIN_SECONDARY,
            solver_kwargs={"variant": ZhangStageVariant.SECANT},
        ),
    )
