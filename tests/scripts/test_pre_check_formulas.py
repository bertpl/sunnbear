"""`scripts/pre_check_formulas.py` finds each kind of change of a formula, checks the test problems of new and
changed formulas that the change can affect, and fails only if a check finds an error."""

import functools
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import mpmath
import pytest

from scripts import pre_check_formulas
from scripts.formula_outputs import CandidateOutputs, FormulaOutputs, RecipeCounts, save_formula_outputs
from scripts.pre_check_formulas import (
    FormulaChange,
    FormulaChangeKind,
    FormulaCheckResults,
    check_formula,
    compare,
    compute_outputs_of_both_versions,
    compute_param_tuple_pool_counts,
    describe_all_formulas,
    describe_formula,
    resolve_commit,
    select_param_values_to_check,
)
from sunnbear._core.problems.core import CRange, ParamAxis, ParamProductGrid
from tests.problems.helpers.example_formulas import ExampleCubic, ExampleOddPower
from tests.problems.helpers.finite_values import FiniteValuesSpec
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec

_CANDIDATE_OUTPUTS = CandidateOutputs(
    a=-2.0, b=2.0, c_range=CRange(-1.0, 1.0), function_values=(*(float(i) for i in range(13)), math.nan, "ValueError")
)
_FORMULA_OUTPUTS = FormulaOutputs(
    number=(99, 801),
    name="Example cubic",
    counts_per_recipe=(RecipeCounts(n_generated_tuples=3, n_valid_tuples=2),),
    candidate_outputs={(0.0,): _CANDIDATE_OUTPUTS, (1.0,): _CANDIDATE_OUTPUTS},
)


def _with_candidate_outputs(**changes: object) -> FormulaOutputs:
    """Return `_FORMULA_OUTPUTS`, with these attributes of its 1st candidate changed."""
    return replace(
        _FORMULA_OUTPUTS, candidate_outputs={(0.0,): replace(_CANDIDATE_OUTPUTS, **changes), (1.0,): _CANDIDATE_OUTPUTS}
    )


def _with_function_value(value: float | str, *, index: int) -> FormulaOutputs:
    """Return `_FORMULA_OUTPUTS`, with this function value of its 1st candidate changed."""
    values = list(_CANDIDATE_OUTPUTS.function_values)
    values[index] = value
    return _with_candidate_outputs(function_values=tuple(values))


# ==================================================================================================
#  What changed
# ==================================================================================================
@pytest.mark.parametrize(
    "base_outputs, current_outputs, expected_kind",
    [
        # a NaN from `float("nan")` is another object than `math.nan`, as after reading a file
        pytest.param(_FORMULA_OUTPUTS, _with_function_value(float("nan"), index=13), None, id="nothing"),
        pytest.param(None, _FORMULA_OUTPUTS, FormulaChangeKind.NEW, id="new"),
        pytest.param(_FORMULA_OUTPUTS, None, FormulaChangeKind.REMOVED, id="removed"),
        pytest.param(
            _FORMULA_OUTPUTS, replace(_FORMULA_OUTPUTS, number=(99, 1)), FormulaChangeKind.RENUMBERED, id="number"
        ),
        pytest.param(
            _FORMULA_OUTPUTS, replace(_FORMULA_OUTPUTS, name="Cubic"), FormulaChangeKind.RENUMBERED, id="name"
        ),
        pytest.param(
            _FORMULA_OUTPUTS,
            _with_function_value(math.nextafter(1.0, 2.0), index=1),
            FormulaChangeKind.CHANGED,
            id="last_bit",
        ),
        pytest.param(
            _FORMULA_OUTPUTS, _with_function_value(1.0, index=13), FormulaChangeKind.CHANGED, id="nan_to_value"
        ),
        pytest.param(
            _FORMULA_OUTPUTS, _with_function_value("TypeError", index=14), FormulaChangeKind.CHANGED, id="other_error"
        ),
        pytest.param(_FORMULA_OUTPUTS, _with_candidate_outputs(b=3.0), FormulaChangeKind.CHANGED, id="interval"),
        pytest.param(
            _FORMULA_OUTPUTS,
            _with_candidate_outputs(c_range=CRange(-1.0, 2.0)),
            FormulaChangeKind.CHANGED,
            id="c_range",
        ),
        pytest.param(
            _FORMULA_OUTPUTS,
            replace(_FORMULA_OUTPUTS, candidate_outputs={(0.0,): _CANDIDATE_OUTPUTS}),
            FormulaChangeKind.CHANGED,
            id="removed_test_problem",
        ),
        pytest.param(
            replace(_FORMULA_OUTPUTS, candidate_outputs={(0.0,): _CANDIDATE_OUTPUTS}),
            _FORMULA_OUTPUTS,
            FormulaChangeKind.CHANGED,
            id="new_test_problem",
        ),
        pytest.param(
            _FORMULA_OUTPUTS,
            replace(_FORMULA_OUTPUTS, counts_per_recipe=(RecipeCounts(n_generated_tuples=4, n_valid_tuples=2),)),
            FormulaChangeKind.CHANGED,
            id="recipe_counts",
        ),
    ],
)
def test_the_comparison_finds_each_kind_of_change(base_outputs, current_outputs, expected_kind):
    """A formula is reported with the kind of its change, and not at all if it gives the same outputs."""
    # --- arrange ----------------------
    base_outputs_by_stable_id, current_outputs_by_stable_id = (
        {
            stable_id: outputs
            for stable_id, outputs in (("cubic", outputs), ("other", _FORMULA_OUTPUTS))
            if outputs is not None
        }
        for outputs in (base_outputs, current_outputs)
    )

    # --- act --------------------------
    changes = compare(base_outputs_by_stable_id, current_outputs_by_stable_id)

    # --- assert -----------------------
    if expected_kind is None:
        assert changes == []
    else:
        [change] = changes
        assert (change.stable_id, change.kind) == ("cubic", expected_kind)


@pytest.mark.parametrize(
    "current_outputs, expected_change",
    [
        pytest.param(_FORMULA_OUTPUTS, 0.0, id="nothing"),
        pytest.param(_with_function_value(5.0, index=4), 0.2, id="value"),
        pytest.param(_with_function_value(-4.0, index=4), 2.0, id="sign"),
        pytest.param(_with_function_value(math.nan, index=4), math.inf, id="to_nan"),
        pytest.param(_with_function_value(1.0, index=14), math.inf, id="from_error"),
        # without the same c-range, the values at index 1 belong to different values of c
        pytest.param(
            _with_candidate_outputs(
                c_range=CRange(-1.0, 2.0),
                function_values=(0.0, 9.0, 9.0, 3.0, 9.0, 9.0, 8.0, 9.0, 9.0, 9.0, 9.0, 9.0, 12.0, 9.0, 9.0),
            ),
            0.25,
            id="only_at_c_0",
        ),
        pytest.param(_with_candidate_outputs(b=3.0, function_values=(1.0,) * 15), 0.0, id="other_x_values"),
    ],
)
def test_the_largest_change_compares_function_values_at_the_same_points(current_outputs, expected_change):
    """The change is relative to the larger value, and infinite if a value becomes or stops being finite."""
    # --- arrange ----------------------
    change = FormulaChange(stable_id="cubic", base_outputs=_FORMULA_OUTPUTS, current_outputs=current_outputs)

    # --- act / assert -----------------
    assert change.largest_relative_change_of_function_values() == pytest.approx(expected_change)


@pytest.mark.parametrize(
    "base_outputs, is_given_by_hand, expected",
    [
        pytest.param(None, False, [(0.0,), (1.0,)], id="new_formula"),
        pytest.param(
            replace(_FORMULA_OUTPUTS, candidate_outputs={(1.0,): _CANDIDATE_OUTPUTS}),
            False,
            [(0.0,)],
            id="only_new_ones",
        ),
        pytest.param(
            replace(_FORMULA_OUTPUTS, candidate_outputs={(1.0,): _CANDIDATE_OUTPUTS}),
            True,
            [(0.0,), (1.0,)],
            id="by_hand",
        ),
        pytest.param(_with_function_value(1.0, index=0), False, [(0.0,), (1.0,)], id="changed_value"),
        pytest.param(_FORMULA_OUTPUTS, True, [(0.0,), (1.0,)], id="unchanged_and_by_hand"),
    ],
)
def test_only_new_test_problems_are_checked_if_the_others_did_not_change(base_outputs, is_given_by_hand, expected):
    """Only the new test problems are checked, unless another one changed or `--formulas` names the formula."""
    # --- arrange ----------------------
    if base_outputs is _FORMULA_OUTPUTS:
        change = None
    else:
        change = FormulaChange(stable_id="cubic", base_outputs=base_outputs, current_outputs=_FORMULA_OUTPUTS)

    # --- act / assert -----------------
    assert select_param_values_to_check(_FORMULA_OUTPUTS, change, is_given_by_hand=is_given_by_hand) == expected


# ==================================================================================================
#  The checks
# ==================================================================================================
def _mpmath_cubic(x: float, c: float, p1: float, *, error: float) -> mpmath.mpf:
    """Return mpmath's value of `ExampleCubic`, plus `error`."""
    return mpmath.mpf(x) ** 3 - mpmath.mpf(p1) * x - c + error


def _raise_value_error(*_args: float) -> mpmath.mpf:
    """Raise an error."""
    raise ValueError


@pytest.fixture
def set_specs(monkeypatch):
    """Return a function that sets `ExampleCubic`'s mpmath function, if any, its expected sign to the right of 0, and
    the x-values, if any, at which the formula has to be finite."""

    def set_specs(
        mpmath_function, *, sign_right_of_root: float = 1.0, x_values_to_be_finite_at: tuple[float, ...] = ()
    ) -> None:
        """Replace the specs of the shipped formulas by those of `ExampleCubic`."""
        mpmath_specs = []
        if mpmath_function is not None:
            mpmath_specs.append(
                MpmathComparisonSpec(
                    formula_number=ExampleCubic.number, mpmath_function=mpmath_function, x_values_at_each_c=(0.5, 1.5)
                )
            )
        sign_change_spec = SignChangeSpec(
            formula_number=ExampleCubic.number,
            c_values=(0.0,),
            roots_to_check=lambda _problem, _c: [RootToCheck(x=0.0, sign_right_of_root=sign_right_of_root)],
            x_value_pairs_around_root=lambda _problem, _root: [(-0.1, 0.1)],
            is_checked=lambda problem: problem.id.param_values == (0.0,),
        )
        finite_values_specs = []
        if x_values_to_be_finite_at:
            finite_values_specs.append(
                FiniteValuesSpec(
                    formula_number=ExampleCubic.number,
                    x_and_c_values=lambda _problem: [(x, 0.0) for x in x_values_to_be_finite_at],
                )
            )
        monkeypatch.setattr(pre_check_formulas, "collect_finite_values_specs", lambda: finite_values_specs)
        monkeypatch.setattr(pre_check_formulas, "collect_mpmath_comparison_specs", lambda: mpmath_specs)
        monkeypatch.setattr(pre_check_formulas, "collect_sign_change_specs", lambda: [sign_change_spec])

    return set_specs


@pytest.mark.only_with_numba_jit
@pytest.mark.parametrize(
    "mpmath_function, sign_right_of_root, n_mpmath_not_judged, expected_errors",
    [
        pytest.param(functools.partial(_mpmath_cubic, error=0.0), 1.0, 0, [], id="correct"),
        pytest.param(None, 1.0, 2, [], id="no_mpmath_spec"),
        pytest.param(lambda *_args: None, 1.0, 2, [], id="no_mpmath_value"),
        pytest.param(
            functools.partial(_mpmath_cubic, error=1e-3), 1.0, 0, [("mpmath", 0.0), ("mpmath", 0.2)], id="wrong_value"
        ),
        pytest.param(
            _raise_value_error,
            1.0,
            0,
            [("mpmath, which raised ValueError", 0.0), ("mpmath, which raised ValueError", 0.2)],
            id="error",
        ),
        pytest.param(None, -1.0, 2, [("sign next to a root", 0.0)], id="wrong_sign"),
    ],
)
def test_each_check_runs_on_every_test_problem(
    set_specs, mpmath_function, sign_right_of_root, n_mpmath_not_judged, expected_errors
):
    """A failed check, or one that raises, is an error, and a test problem that a check can't judge is counted."""
    # --- arrange ----------------------
    set_specs(mpmath_function, sign_right_of_root=sign_right_of_root)

    # --- act --------------------------
    results = check_formula(ExampleCubic(), [(0.0,), (0.2,)])

    # --- assert -----------------------
    assert results.n_per_validation_result.total() == 2
    assert results.n_not_judged_per_check.get("mpmath", 0) == n_mpmath_not_judged
    assert results.n_not_judged_per_check.get("sign next to a root", 0) == 1
    assert results.n_not_judged_per_check.get("effect of c", 0) == 0
    assert [(name, problem_id.param_values[0]) for name, problem_id in results.errors] == expected_errors


@pytest.mark.only_with_numba_jit
@pytest.mark.parametrize(
    "x_values, n_not_judged, n_errors",
    [
        pytest.param((), 2, 0, id="no_spec"),
        pytest.param((0.0, 1.5), 0, 0, id="finite"),
        pytest.param((0.0, math.nan), 0, 2, id="nan"),
    ],
)
def test_the_values_are_checked_where_the_function_could_fail(set_specs, x_values, n_not_judged, n_errors):
    """A test problem with a value that is not finite is an error, and without a spec, no test problem is judged."""
    # --- arrange ----------------------
    set_specs(None, x_values_to_be_finite_at=x_values)

    # --- act --------------------------
    results = check_formula(ExampleCubic(), [(0.0,), (0.2,)])

    # --- assert -----------------------
    assert results.n_not_judged_per_check.get("finite values", 0) == n_not_judged
    assert [name for name, _ in results.errors] == n_errors * ["finite values"]


@pytest.mark.only_with_numba_jit
def test_the_values_at_the_bounds_are_checked_except_for_published_test_problems(set_specs, monkeypatch):
    """A test problem whose function underflows at a bound is an error, unless it is a published one."""
    # --- arrange ----------------------
    set_specs(None)
    # at p1 = 0, the cubic is x^3, which underflows to 0 at 10^-110
    monkeypatch.setattr(ExampleCubic, "interval_bounds", lambda _self, p1: (-1.0, 1e-110))

    # --- act --------------------------
    results = check_formula(ExampleCubic(), [(0.0,)])
    monkeypatch.setattr(pre_check_formulas, "_PUBLISHED_TEST_PROBLEMS_CATEGORY_NUMBER", ExampleCubic.number[0])
    results_of_published_test_problem = check_formula(ExampleCubic(), [(0.0,)])

    # --- assert -----------------------
    assert "values at the bounds" in [name for name, _ in results.errors]
    assert "values at the bounds" not in [name for name, _ in results_of_published_test_problem.errors]
    assert results_of_published_test_problem.n_not_judged_per_check["values at the bounds"] == 1


@pytest.mark.only_with_numba_jit
def test_validation_counts_the_test_problems_per_reason(set_specs, monkeypatch):
    """A rejection by the pipeline's candidate validation is counted by its reason, and is no error."""
    # --- arrange ----------------------
    set_specs(None)
    # [1000, 1004] lies far from 0 for its width, and the cubic has no sign change on [1, 2]
    intervals = {0.0: (1000.0, 1004.0), 0.2: (1.0, 2.0)}
    monkeypatch.setattr(ExampleCubic, "interval_bounds", lambda _self, p1: intervals[p1])

    # --- act --------------------------
    results = check_formula(ExampleCubic(), [(0.0,), (0.2,)])

    # --- assert -----------------------
    assert results.n_per_validation_result == {
        "bound_to_width_ratio": 1,
        "calibration_no_sign_change_within_limit_at_0": 1,
    }


def test_the_report_knows_the_name_of_every_check(set_specs):
    """`_CHECK_NAMES` holds the name of each check that runs on a test problem."""
    # --- arrange ----------------------
    set_specs(None)

    # --- act --------------------------
    checks = pre_check_formulas._create_checks(ExampleCubic())

    # --- assert -----------------------
    assert checks.keys() == set(pre_check_formulas._CHECK_NAMES)


def test_the_counts_of_a_pool_hold_every_visited_combination(monkeypatch):
    """A recipe with an `n_tuples` gets the counts of its pool, which also hold the rejected combinations."""
    # --- arrange ----------------------
    axes = (ParamAxis("p1", 1.0, 7.0, 1.0),)
    recipes = (ParamProductGrid(axes=axes), ParamProductGrid(axes=axes, n_tuples=2))
    monkeypatch.setattr(ExampleOddPower, "recipes", lambda _self: recipes)

    # --- act / assert -----------------
    assert compute_param_tuple_pool_counts(ExampleOddPower()) == (
        None,
        RecipeCounts(n_generated_tuples=7, n_valid_tuples=4),
    )


# ==================================================================================================
#  The 2 versions
# ==================================================================================================
# This script replaces `formula_outputs.py` in the tests. It copies the outputs that lie beside the sunnbear that it
# imports.
_FAKE_FORMULA_OUTPUTS_SCRIPT = """
import shutil
import sys
from pathlib import Path

import sunnbear

shutil.copyfile(Path(sunnbear.__file__).with_name("outputs.json"), sys.argv[1])
"""


@pytest.fixture
def git_repo(tmp_path, monkeypatch):
    """Return a temporary git repo with 2 commits, of which only the 2nd one has `formula_outputs.py`, and let
    `pre_check_formulas.py` use this repo. The checkout has other outputs than the commits."""

    def run_git(*args: str) -> None:
        """Run 1 git command in the repo."""
        identity = ("-c", "user.name=a", "-c", "user.email=a@b.c", "-c", "commit.gpgsign=false")
        subprocess.run(["git", *identity, *args], cwd=tmp_path, check=True)  # noqa: S603, S607 -- fixed arguments

    init_path = tmp_path / "src" / "sunnbear" / "__init__.py"
    init_path.parent.mkdir(parents=True)
    init_path.touch()
    outputs_path = init_path.with_name("outputs.json")
    save_formula_outputs(outputs_path, {"cubic": replace(_FORMULA_OUTPUTS, name="base")})
    run_git("init", "--quiet")
    run_git("add", ".")
    run_git("commit", "--quiet", "-m", "without the script")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "formula_outputs.py").write_text(_FAKE_FORMULA_OUTPUTS_SCRIPT)
    run_git("add", ".")
    run_git("commit", "--quiet", "-m", "with the script")
    save_formula_outputs(outputs_path, {"cubic": replace(_FORMULA_OUTPUTS, name="checkout")})
    monkeypatch.setattr(pre_check_formulas, "_ROOT_FOLDER", tmp_path)
    return tmp_path


def test_each_version_computes_its_outputs_with_its_own_code(git_repo):
    """The base version runs its committed files, and the current version the files of the checkout."""
    # --- act --------------------------
    base_outputs_by_stable_id, current_outputs_by_stable_id = compute_outputs_of_both_versions(resolve_commit("HEAD"))

    # --- assert -----------------------
    assert base_outputs_by_stable_id["cubic"].name == "base"
    assert current_outputs_by_stable_id["cubic"].name == "checkout"


def test_an_unusable_base_version_gives_a_message(git_repo):
    """A base version that git doesn't know, or that has no `formula_outputs.py`, stops the command with a message."""
    # --- act / assert -----------------
    with pytest.raises(SystemExit, match="git knows no tag, branch or commit 'unknown'"):
        resolve_commit("unknown")
    with pytest.raises(SystemExit, match=r"has no scripts/formula_outputs\.py"):
        compute_outputs_of_both_versions(resolve_commit("HEAD~1"))


# ==================================================================================================
#  The report
# ==================================================================================================
def test_the_block_of_a_changed_formula():
    """The block compares the recipes with the base version, and lists what the checks found."""
    # --- arrange ----------------------
    formula = ExampleOddPower()
    current_outputs = replace(
        _with_function_value(5.0, index=4),
        counts_per_recipe=(
            RecipeCounts(n_generated_tuples=50, n_valid_tuples=1),
            RecipeCounts(n_generated_tuples=2, n_valid_tuples=2),
        ),
    )
    results = FormulaCheckResults(
        n_per_validation_result={"pass": 1, "bisection_count_not_exact": 1},
        n_not_judged_per_check={"mpmath": 2},
        errors=tuple(("effect of c", formula.build_candidate((2.0 * i + 1.0,)).id) for i in range(12)),
    )

    # --- act --------------------------
    block = describe_formula(
        current_outputs,
        FormulaChange(stable_id="cubic", base_outputs=_FORMULA_OUTPUTS, current_outputs=current_outputs),
        results,
        param_tuple_pool_counts_per_recipe=(None, RecipeCounts(n_generated_tuples=1000, n_valid_tuples=250)),
        base_commit="abcd1234",
    )

    # --- assert -----------------------
    assert (
        block
        == """\
f99.801  Example cubic                                                  base: abcd1234
  changed:     function values of 1 of 2 test problems, by a relative 2.0e-01 at most
  recipes:     recipe    tuples   valid   rejected by conditions
                    1        50       1    49   (98%)        base: 3 tuples, 2 valid
                    2         2       2     0                base: none; pool: 25% of 1,000 visited combinations valid
               3 valid tuples, 1 near-duplicate, 2 test problems
               base: 2 valid tuples, 0 near-duplicates, 2 test problems
  checked:     all 2 test problems
  validation:  1 of 2 pass
                  1  bisection_count_not_exact
  not judged:     2  mpmath
  errors:      12
                 12  effect of c:
                       f99.802[p1=1]
                       f99.802[p1=3]
                       f99.802[p1=5]
                       f99.802[p1=7]
                       f99.802[p1=9]
                       f99.802[p1=11]
                       f99.802[p1=13]
                       f99.802[p1=15]
                       f99.802[p1=17]
                       f99.802[p1=19]
                       and 2 more"""
    )


@pytest.mark.parametrize(
    "base_outputs, expected_lines",
    [
        pytest.param(None, ["new formula"], id="new"),
        pytest.param(
            replace(_with_candidate_outputs(b=3.0, c_range="a reason", function_values=(1.0,) * 5), number=(99, 1)),
            [
                "number or name, from f99.1  Example cubic",
                "interval of 1 of 2 test problems",
                "c-range of 1 of 2 test problems",
            ],
            id="number_interval_and_c_range",
        ),
        pytest.param(
            _with_function_value(math.inf, index=0),
            ["function values of 1 of 2 test problems, some of them to or from an error, NaN or infinity"],
            id="from_infinity",
        ),
        pytest.param(
            replace(_FORMULA_OUTPUTS, candidate_outputs={(1.0,): _CANDIDATE_OUTPUTS, (2.0,): _CANDIDATE_OUTPUTS}),
            ["1 new test problems, 1 removed"],
            id="other_test_problems",
        ),
        pytest.param(
            replace(
                _FORMULA_OUTPUTS,
                counts_per_recipe=(*_FORMULA_OUTPUTS.counts_per_recipe, *_FORMULA_OUTPUTS.counts_per_recipe),
            ),
            ["only the counts of its recipes"],
            id="only_counts",
        ),
    ],
)
def test_the_block_says_how_the_formula_changed(base_outputs, expected_lines):
    """Each kind of difference has a line of its own, and the lines on the checks are left out if nothing is checked."""
    # --- act --------------------------
    block = describe_formula(
        _FORMULA_OUTPUTS,
        FormulaChange(stable_id="cubic", base_outputs=base_outputs, current_outputs=_FORMULA_OUTPUTS),
        FormulaCheckResults(n_per_validation_result={}, n_not_judged_per_check={}, errors=()),
        param_tuple_pool_counts_per_recipe=(None,),
        base_commit="abcd1234",
    )

    # --- assert -----------------------
    lines = block.splitlines()
    i_recipes = next(i for i, line in enumerate(lines) if line.startswith("  recipes:"))
    assert [line[15:] for line in lines[1:i_recipes]] == expected_lines
    assert lines[-1] == "  checked:     nothing, because there are no new or changed test problems"


# ==================================================================================================
#  The command
# ==================================================================================================
@pytest.fixture
def current_outputs_by_stable_id(monkeypatch, tmp_path, set_specs):
    """Let the command find only the 2 example formulas in the checkout, and return their outputs."""
    monkeypatch.setattr(ExampleCubic, "stable_id", "cubic")
    monkeypatch.setattr(ExampleOddPower, "stable_id", "oddpower")
    set_specs(None)
    formulas = [ExampleCubic(), ExampleOddPower()]
    monkeypatch.setattr(pre_check_formulas, "shipped_formulas", lambda: formulas)
    monkeypatch.setattr(pre_check_formulas, "resolve_commit", lambda _base: "abcd1234")
    monkeypatch.setattr(pre_check_formulas, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(pre_check_formulas, "_REPORT_PATH", tmp_path / "pre_check" / "report.txt")
    return {formula.stable_id: FormulaOutputs.compute(formula) for formula in formulas}


def _run_command(monkeypatch, *args: str, base_outputs_by_stable_id, current_outputs_by_stable_id) -> None:
    """Run the command with these arguments, and with these outputs of the 2 versions."""
    monkeypatch.setattr(
        pre_check_formulas,
        "compute_outputs_of_both_versions",
        lambda _commit: (base_outputs_by_stable_id, current_outputs_by_stable_id),
    )
    monkeypatch.setattr(sys, "argv", ["pre_check_formulas", *args])
    pre_check_formulas.main()


def _rows_of_table(report: str) -> list[str]:
    """Return each row of the report's closing table, with 1 space between the words."""
    _, rows, sums = report.split("\n" + "-" * 137 + "\n")
    return [" ".join(line.split()) for line in (*rows.splitlines(), *sums.splitlines())]


@pytest.mark.only_with_numba_jit
def test_the_command_passes_if_no_check_finds_an_error(monkeypatch, capsys, current_outputs_by_stable_id):
    """A new test problem is checked, and a removed and a renumbered formula are only listed."""
    # --- arrange ----------------------
    cubic, odd_power = current_outputs_by_stable_id["cubic"], current_outputs_by_stable_id["oddpower"]
    all_but_1 = {key: value for key, value in cubic.candidate_outputs.items() if key != (0.2,)}
    base_outputs_by_stable_id = {
        "cubic": replace(cubic, candidate_outputs=all_but_1),
        "oddpower": replace(odd_power, number=(99, 1)),
        "gone": replace(odd_power, number=(98, 1), name="Removed formula"),
    }

    # --- act --------------------------
    _run_command(
        monkeypatch,
        base_outputs_by_stable_id=base_outputs_by_stable_id,
        current_outputs_by_stable_id=current_outputs_by_stable_id,
    )

    # --- assert -----------------------
    report = pre_check_formulas._REPORT_PATH.read_text()
    assert report in capsys.readouterr().out + "\n"
    assert "only the new ones, 1 of 6 test problems" in report
    assert "errors:      none   (effect of c, values at the bounds)" in report
    assert _rows_of_table(report) == [
        "f98.1 Removed formula removed 4 0 0 4 0 0",
        "f99.801 Example cubic changed 5 6 1 0 1 0",
        "f99.802 Example odd power renumbered, was f99.1 4 4 0 0 0 0",
        "sum all 1 formulas of category 98 4 0 0 4 0 0",
        "sum all 2 formulas of category 99 9 10 1 0 1 0",
        "sum all 3 formulas 13 10 1 4 1 0",
    ]


def test_the_table_tells_a_renamed_formula_from_a_renumbered_one():
    """A formula of which only the name changed is listed as renamed, under its new name."""
    # --- arrange ----------------------
    base_outputs_by_stable_id = {"cubic": _FORMULA_OUTPUTS}
    current_outputs_by_stable_id = {"cubic": replace(_FORMULA_OUTPUTS, name="Cubic")}
    [change] = compare(base_outputs_by_stable_id, current_outputs_by_stable_id)

    # --- act --------------------------
    table = describe_all_formulas(
        base_outputs_by_stable_id, current_outputs_by_stable_id, {"cubic": change}, results_by_stable_id={}
    )

    # --- assert -----------------------
    assert _rows_of_table(table)[0] == "f99.801 Cubic renamed 2 2 0 0 0 0"


@pytest.mark.only_with_numba_jit
def test_the_command_fails_if_a_check_finds_an_error(monkeypatch, set_specs, current_outputs_by_stable_id):
    """An unchanged formula that `--formulas` names is checked, and the command writes the report before it fails."""
    # --- arrange ----------------------
    set_specs(functools.partial(_mpmath_cubic, error=1e-3))

    # --- act --------------------------
    with pytest.raises(SystemExit, match="The checks found 6 errors"):
        _run_command(
            monkeypatch,
            "--formulas",
            "99.801",
            base_outputs_by_stable_id=current_outputs_by_stable_id,
            current_outputs_by_stable_id=current_outputs_by_stable_id,
        )

    # --- assert -----------------------
    report = pre_check_formulas._REPORT_PATH.read_text()
    assert "changed:     nothing" in report
    assert "all 6 test problems" in report
    assert "f99.801[p1=0.2]" in report
    assert _rows_of_table(report)[0] == "f99.801 Example cubic unchanged 6 6 0 0 6 6"


@pytest.mark.parametrize("number, is_known", [("99", True), ("99.8", False)])
def test_the_option_formulas_selects_a_formula_or_a_family(
    monkeypatch, capsys, current_outputs_by_stable_id, number, is_known
):
    """A family's number selects each of its formulas, and a number that selects none is an error."""
    # --- arrange ----------------------
    checked_stable_ids = []

    def check_formulas(formulas, _param_values_to_check_by_stable_id):
        """Keep the formulas, and return empty results."""
        checked_stable_ids.extend(formula.stable_id for formula in formulas)
        empty_results = FormulaCheckResults(n_per_validation_result={}, n_not_judged_per_check={}, errors=())
        return dict.fromkeys(checked_stable_ids, empty_results)

    monkeypatch.setattr(pre_check_formulas, "check_formulas", check_formulas)
    run_command = functools.partial(
        _run_command,
        monkeypatch,
        "--formulas",
        number,
        base_outputs_by_stable_id=current_outputs_by_stable_id,
        current_outputs_by_stable_id=current_outputs_by_stable_id,
    )

    # --- act / assert -----------------
    if is_known:
        run_command()
        assert checked_stable_ids == ["cubic", "oddpower"]
    else:
        with pytest.raises(SystemExit):
            run_command()
        assert "no formula has a number that is or starts with 99.8" in capsys.readouterr().err
