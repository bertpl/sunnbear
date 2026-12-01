import pytest

from sunnbear._core.problems.core import CandidateTestProblem, CRange, ProblemId
from sunnbear._core.problems.core import (
    TestProblem as _TestProblem,  # The underscore alias keeps pytest from collecting the class.
)
from tests.problems.helpers.example_formulas import ExampleCubic

PROBLEM_ID = ProblemId((99, 801), ("p1",), (0.2,))


# ==================================================================================================
#  Well-definedness
# ==================================================================================================
@pytest.mark.parametrize("a, b", [(1.0, -1.0), (0.0, 0.0)])  # reversed and degenerate are both ill-defined
def test_candidate_rejects_ill_defined_bracket(a, b):
    with pytest.raises(ValueError, match="a < b"):
        CandidateTestProblem(id=PROBLEM_ID, formula=ExampleCubic(), a=a, b=b)


@pytest.mark.parametrize("a, b", [(1.0, -1.0), (0.0, 0.0)])
def test_calibrated_type_rejects_ill_defined_bracket(a, b):
    with pytest.raises(ValueError, match="a < b"):
        _TestProblem(id=PROBLEM_ID, formula=ExampleCubic(), a=a, b=b, c_range=CRange(c_min=-1.0, c_max=1.0))
