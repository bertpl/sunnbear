"""This module selects a few candidates of each recipe of a formula, for tests that are too slow for all of them."""

from sunnbear._core.problems.core import CandidateTestProblem, Formula


def first_middle_and_last_candidate_per_recipe(formula: Formula) -> list[CandidateTestProblem]:
    """Return the candidates of the first, the middle and the last valid tuple of each recipe."""
    candidates = []
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.check_param_tuple_validity(*t)]
        candidates += [formula.build_candidate(t) for t in (tuples[0], tuples[len(tuples) // 2], tuples[-1])]
    return candidates
