"""This module holds `ZhangStageVariant`, the variants of `ZhangStage`."""

from enum import StrEnum


class ZhangStageVariant(StrEnum):
    """`ZhangStageVariant` names the variants of `ZhangStage`, 1 per option of Stage (2013); see `ZhangStage`."""

    MIDPOINT_ONLY = "midpoint_only"
    BISECTION = "bisection"
    SECANT = "secant"
