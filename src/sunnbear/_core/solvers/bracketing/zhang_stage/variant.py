"""This module holds `ZhangStageVariant`, the variants of `ZhangStage`."""

from enum import StrEnum


class ZhangStageVariant(StrEnum):
    """`ZhangStageVariant` names the ways in which `ZhangStage` handles an interpolated x-value outside the interval.

    The docstring of `ZhangStage` describes each variant.
    """

    MIDPOINT_ONLY = "midpoint_only"
    BISECTION = "bisection"
    SECANT = "secant"
