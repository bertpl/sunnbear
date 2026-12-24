"""This module holds the shared recipe summaries of the 2 filter gains."""

# This is the summary of the recipe that sweeps the filter's order at the level 1/2.
ROOT_HALFWAY_DOWN_GAIN_STEP_SUMMARY = (
    "The root lies halfway down the step, which ranges from a gentle slope to nearly a jump. Steeper steps are harder."
)

# This is the summary of the subset of the pairs of the filter's order and the level.
ROOT_IN_GAIN_STEP_OR_TAIL_SUMMARY = (
    "The root lies anywhere from halfway down the step to deep in its tail. Steeper steps and roots deeper in the tail "
    "are harder, up to the hardest test problems of this formula."
)
