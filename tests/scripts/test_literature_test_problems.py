"""The generated files of `data/literature_test_problems/` agree with the folder's source files and decisions.

The tests do not run the row comparison in `matching`, because another sympy version could change a match.
"""

import ast
import inspect
import math
import re
import textwrap

import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation.check2_c_range_calibration import (
    calibrate_c_range,
)
from sunnbear._core.problems.catalog.c01_published_test_problems import PublishedTestProblems
from sunnbear._core.problems.catalog.c01_published_test_problems.c99_modified_published_test_problems import (
    ModifiedPublishedTestProblems,
)
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.presentation import (
    CurveShiftsPerUnitOfC,
    EffectOfC,
    ScalesX,
    ShiftsOrStretchesX,
    ShiftsSinePhase,
    ShiftsXOrY,
)
from tests.problems.helpers.presentations import presentation_of_shipped_formula


def _declares_x_shift_only(formula) -> bool:
    """Return whether `formula`'s presentation declares a shift along x and no shift along y."""
    effect_of_c = presentation_of_shipped_formula(formula).effect_of_c
    if isinstance(effect_of_c, ShiftsXOrY):
        return effect_of_c.y_shift_per_unit_of_c is None
    else:
        return False


_CATEGORY_1_FORMULAS = [formula for formula in FormulaRegistry.formulas() if formula.number[0] == 1]
# _PUBLISHED_FORMULAS are the formulas of category 1 outside subcategory 1.99, and _MODIFIED_FORMULAS those inside it.
_PUBLISHED_FORMULAS = [formula for formula in _CATEGORY_1_FORMULAS if formula.number[1] != 99]
_MODIFIED_FORMULAS = [formula for formula in _CATEGORY_1_FORMULAS if formula.number[1] == 99]
# _FORMULAS_WITHOUT_SINE_PHASE_SHIFT are the formulas of category 1 whose effect of c `_effects_of_c_followed` can
# detect: it compares the formula's value at c with its value at c = 0, and that comparison cannot show a shift of a
# sine's phase, so only the formula's own test cases check a `ShiftsSinePhase`
_FORMULAS_WITHOUT_SINE_PHASE_SHIFT = [
    formula
    for formula in _CATEGORY_1_FORMULAS
    if not isinstance(presentation_of_shipped_formula(formula).effect_of_c, ShiftsSinePhase)
]
# _PUBLISHED_FORMULAS_WITHOUT_X_SHIFT are the published formulas that declare another effect of c than the shift along
# x, by the exception to category 1's rule
_PUBLISHED_FORMULAS_WITHOUT_X_SHIFT = [
    formula for formula in _PUBLISHED_FORMULAS if not _declares_x_shift_only(formula)
]
# _FIRST_RUN_LINES are the rows of a small survey on its first run, each as (row id, subcategory, final status).
_FIRST_RUN_LINES = [
    ("a:1", "1.1", "new"),
    ("a:2", "1.1", "duplicate"),
    ("a:3", "1.1", "new"),
    ("b:1", "1.1", "incomplete"),  # b has no new row, so it gets no number
    ("c:1", "1.2", "new"),
    ("d:1", "1.1", "new"),
    ("d:2", "1.1", "new"),
    ("d:3", "1.1", "new"),
]


# ==================================================================================================
#  Fixtures
# ==================================================================================================
@pytest.fixture(scope="module")
def mc_tuples():
    """Return the largest size of the shipped Monte Carlo tuple set, which supplies the c-values for c-range
    calibration."""
    return load_mc_tuples(max(MCTuplesSize))


@pytest.fixture(scope="module")
def folder(script_modules):
    """Return the repo's data folder."""
    return script_modules["data_files"].DataFolder.in_repo()


@pytest.fixture(scope="module")
def sources(script_modules, folder):
    """Return the sources of the source files, in time order."""
    return script_modules["data_files"].read_sources(folder.sources_dir)


@pytest.fixture(scope="module")
def rows(script_modules, folder):
    """Return the rows of the committed `rows.csv`."""
    return script_modules["data_files"].read_rows_table(folder.rows_file)


@pytest.fixture(scope="module")
def decisions(script_modules, folder):
    """Return the committed decisions."""
    return script_modules["data_files"].read_decisions(folder.decisions_file)


@pytest.fixture(scope="module")
def formula_decisions(script_modules, folder):
    """Return the committed decisions of the formulas."""
    return script_modules["data_files"].read_formula_decisions(folder.formula_decisions_file)


@pytest.fixture(scope="module")
def committed_formulas_table(script_modules, folder):
    """Return the formulas of the committed `formulas.csv`."""
    return script_modules["formulas"].FormulasTable.read(folder.formulas_file)


# ==================================================================================================
#  The committed files
# ==================================================================================================
def test_rows_table_holds_the_rows_of_the_source_files(sources, rows):
    """`rows.csv` holds exactly the rows of the source files, in time order."""
    # --- arrange / act ----------------
    from_sources = [
        (row.row_id, source.year, source.subcategory, row.f, row.f_description, row.parameters, row.interval)
        for source in sources
        for row in source.rows
    ]
    from_table = [(r.row_id, r.year, r.subcategory, r.f, r.f_description, r.parameters, r.interval) for r in rows]

    # --- assert -----------------------
    assert from_table == from_sources


def test_rows_table_applies_every_decision(script_modules, rows, decisions):
    """The final statuses in `rows.csv` equal its automatic statuses with every decision applied."""
    # --- arrange ----------------------
    automatic_statuses = {row.row_id: row.automatic_status for row in rows}

    # --- act --------------------------
    final_statuses = script_modules["statuses"].decide_final_statuses(automatic_statuses, decisions)

    # --- assert -----------------------
    assert {row.row_id: row.final_status for row in rows} == final_statuses


def test_rows_table_has_no_problems(script_modules, rows, decisions):
    """The final statuses in `rows.csv` have no problems: every row is decided and names only earlier rows."""
    # --- act --------------------------
    problems = script_modules["statuses"].find_problems({row.row_id: row.final_status for row in rows}, decisions)

    # --- assert -----------------------
    assert problems == []


@pytest.mark.parametrize(
    "file_property, build_method",
    [
        ("summary_file", "summary_markdown"),
        ("timeline_file", "timeline_html"),
    ],
)
def test_overview_file_matches_its_inputs(script_modules, folder, sources, rows, file_property, build_method):
    """Each overview file equals what the script builds from the source files and `rows.csv`."""
    # --- arrange / act ----------------
    overview = script_modules["overview"].Overview.build(sources, rows)
    built = getattr(overview, build_method)()

    # --- assert -----------------------
    assert built == getattr(folder, file_property).read_text(encoding="utf-8")


def test_formulas_file_matches_its_inputs(script_modules, folder, rows, formula_decisions, committed_formulas_table):
    """`formulas.csv` equals what the script builds from `rows.csv`, `formula_decisions.csv` and its own ids."""
    # --- arrange / act ----------------
    formulas_table_cls = script_modules["formulas"].FormulasTable
    built = formulas_table_cls.build(rows, formula_decisions, committed_formulas_table).csv_text()

    # --- assert -----------------------
    assert built == folder.formulas_file.read_text(encoding="utf-8")


def test_formulas_file_holds_every_new_row_once(rows, committed_formulas_table):
    """The active formulas of `formulas.csv` name every `new` row exactly once, and no other row."""
    # --- arrange / act ----------------
    named_row_ids = [
        row_id for formula in committed_formulas_table.formulas if not formula.is_retired for row_id in formula.row_ids
    ]
    new_row_ids = [row.row_id for row in rows if row.final_status.status == "new"]

    # --- assert -----------------------
    assert sorted(named_row_ids) == sorted(new_row_ids)


def test_formulas_file_keeps_each_formula_within_its_source(script_modules, committed_formulas_table):
    """Every row of a formula in `formulas.csv` comes from the formula's own source."""
    # --- arrange / act ----------------
    rows_of_other_sources = [
        (formula.formula_id, row_id)
        for formula in committed_formulas_table.formulas
        for row_id in formula.row_ids
        if script_modules["data_files"].source_id_of_row_id(row_id) != formula.source_id
    ]

    # --- assert -----------------------
    assert rows_of_other_sources == []


def test_formula_decisions_have_no_problems(script_modules, rows, formula_decisions):
    """Every line of `formula_decisions.csv` names known `new` rows of 1 source."""
    # --- arrange / act ----------------
    problems = script_modules["data_files"].FormulaDecision.find_all_problems(formula_decisions, rows)

    # --- assert -----------------------
    assert problems == []


def test_readme_lists_every_subcategory(script_modules, folder):
    """The README's list of subcategories equals `SUBCATEGORY_DESCRIPTIONS`."""
    # --- arrange / act ----------------
    readme = folder.readme_file.read_text(encoding="utf-8")
    listed = dict(re.findall(r"^- `(\d\.\d)`: (.+)$", readme, flags=re.MULTILINE))

    # --- assert -----------------------
    assert listed == script_modules["data_files"].SUBCATEGORY_DESCRIPTIONS


def test_readme_lists_every_status(script_modules, folder):
    """The README's lists of statuses name exactly the decided statuses and the status of an undecided row."""
    # --- arrange / act ----------------
    data_files = script_modules["data_files"]
    readme = folder.readme_file.read_text(encoding="utf-8")
    statuses_section = readme.split("\n## Statuses\n")[1].split("\n## ")[0]
    listed = set(re.findall(r"^- \*\*`(\w+)`:\*\*", statuses_section, flags=re.MULTILINE))

    # --- assert -----------------------
    assert listed == {*data_files.DECIDED_STATUSES, data_files.UNDECIDED}


@pytest.mark.parametrize(
    "file_name, module_name, columns_name",
    [
        ("decisions.csv", "data_files", "DECISION_COLUMNS"),
        ("formula_decisions.csv", "data_files", "FORMULA_DECISION_COLUMNS"),
        ("formulas.csv", "formulas", "FORMULA_COLUMNS"),
    ],
)
def test_readme_lists_every_column(script_modules, folder, file_name, module_name, columns_name):
    """The README's list of the columns of each CSV file equals the columns that the script reads or writes."""
    # --- arrange / act ----------------
    readme = folder.readme_file.read_text(encoding="utf-8")
    pattern = rf"(?:^|\. )`{re.escape(file_name)}` [^\n]*?with the columns (.+?)\."
    columns_sentence = re.search(pattern, readme, re.MULTILINE).group(1)
    listed = re.findall(r"`(\w+)`", columns_sentence)

    # --- assert -----------------------
    assert listed == getattr(script_modules[module_name], columns_name)


def test_readme_lists_every_file(script_modules, folder):
    """The README's table of files names every file of `DataFolder` except the README itself."""
    # --- arrange / act ----------------
    readme = folder.readme_file.read_text(encoding="utf-8")
    files_section = readme.split("\n## Files\n")[1].split("\n## ")[0]
    listed = set(re.findall(r"^\| `([^`/]+)` \|", files_section, re.MULTILINE))
    property_names = [name for name in vars(script_modules["data_files"].DataFolder) if name.endswith("_file")]
    file_names = {getattr(folder, name).name for name in property_names} - {folder.readme_file.name}

    # --- assert -----------------------
    assert listed == file_names


def test_timeline_template_counts_every_status(script_modules):
    """The timeline's line of row counts names exactly the decided statuses and the status of an undecided row."""
    # --- arrange / act ----------------
    data_files = script_modules["data_files"]
    template = script_modules["overview"].TIMELINE_TEMPLATE.read_text(encoding="utf-8")
    counts_line = re.search(r"\$\{c\.rows\} rows: (.*)</p>", template).group(1)
    listed = set(re.findall(r"\$\{c\.(\w+)\}", counts_line))

    # --- assert -----------------------
    assert listed == {*data_files.DECIDED_STATUSES, data_files.UNDECIDED}


# ==================================================================================================
#  The formulas of category 1 in sunnbear's catalog
# ==================================================================================================
@pytest.mark.parametrize("formula", _PUBLISHED_FORMULAS, ids=lambda formula: formula.label)
def test_published_formula_matches_the_survey(formula, sources, committed_formulas_table):
    """A published formula has an active line in `formulas.csv`, and its category's name matches its source.

    The test does not check the location, because the module's author writes it as prose from the formula's rows' keys
    and the source's `where_in_source`.
    """
    # --- arrange / act ----------------
    line = {line.number: line for line in committed_formulas_table.formulas}[formula.number]
    source = {source.source_id: source for source in sources}[line.source_id]
    category = FormulaRegistry.category_of(formula)

    # --- assert -----------------------
    assert not line.is_retired
    assert category.name == source.short_title


def test_published_sources_in_the_catalog_are_complete(committed_formulas_table):
    """A source with a formula in the catalog has each of its active formulas of `formulas.csv` there."""
    # --- arrange ----------------------
    numbers_in_catalog = {formula.number for formula in _PUBLISHED_FORMULAS}
    source_numbers_in_catalog = {number[:3] for number in numbers_in_catalog}

    # --- act --------------------------
    missing = [
        line.formula_id
        for line in committed_formulas_table.formulas
        if not line.is_retired
        and line.source_number in source_numbers_in_catalog
        and line.number not in numbers_in_catalog
    ]

    # --- assert -----------------------
    assert numbers_in_catalog
    assert missing == []


@pytest.mark.parametrize("formula", _MODIFIED_FORMULAS, ids=lambda formula: formula.label)
def test_modified_formula_has_its_published_formula(formula):
    """Formula 1.99.x.y.z modifies formula 1.x.y.z, which exists with the same name and location in the publication."""
    # --- arrange ----------------------
    published_formulas = {published_formula.number: published_formula for published_formula in _PUBLISHED_FORMULAS}

    # --- act --------------------------
    published_formula = published_formulas.get(ModifiedPublishedTestProblems().original_formula_number(formula.number))

    # --- assert -----------------------
    assert published_formula is not None
    assert formula.name == published_formula.name
    location_in_publication = presentation_of_shipped_formula(published_formula).location_in_publication
    assert presentation_of_shipped_formula(formula).location_in_publication == location_in_publication


@pytest.mark.parametrize(
    "category",
    [category for category in FormulaRegistry.categories() if category.number[:2] == (1, 99) and category.number[2:]],
    ids=lambda category: category.label,
)
def test_modified_category_has_the_name_of_its_published_category(category):
    """Category 1.99.x or 1.99.x.y has the name of category 1.x or 1.x.y."""
    # --- arrange ----------------------
    categories = {
        registered_category.number: registered_category for registered_category in FormulaRegistry.categories()
    }

    # --- act --------------------------
    published_category = categories[(1, *category.number[2:])]

    # --- assert -----------------------
    assert category.name == published_category.name


@pytest.mark.parametrize("formula", _CATEGORY_1_FORMULAS, ids=lambda formula: formula.label)
def test_category_1_formula_declares_an_effect_of_c_of_category_1(formula):
    """A formula of category 1 declares 1 of the effects of ``c`` of `PublishedTestProblems.effect_of_c_types`."""
    # --- act --------------------------
    effect_of_c = presentation_of_shipped_formula(formula).effect_of_c

    # --- assert -----------------------
    assert isinstance(effect_of_c, PublishedTestProblems.effect_of_c_types)


@pytest.mark.parametrize("formula", _FORMULAS_WITHOUT_SINE_PHASE_SHIFT, ids=lambda formula: formula.label)
@pytest.mark.parametrize("c", [0.1, -0.1])
def test_category_1_formula_applies_c_as_it_declares(formula, c):
    """A formula of category 1 applies ``c`` as its `effect_of_c` declares; a shift along x moves x by ``c_scale*c``,
    and the formula declares that shift along x and no shift along y."""
    # --- arrange ----------------------
    presentation = presentation_of_shipped_formula(formula)
    effect_name = _effect_of_c_name(presentation.effect_of_c)

    for candidate in formula.build_all_candidates():
        # --- act ----------------------
        effects = _effects_of_c_followed(candidate, c)
        shifts = presentation.compute_curve_shifts_per_unit_of_c(candidate.id.param_values)

        # --- assert -------------------
        assert effect_name in effects, candidate.id
        if effect_name == "shifts x":
            assert shifts == CurveShiftsPerUnitOfC(
                x_shift_per_unit_of_c=PublishedTestProblems.c_scale(candidate.a, candidate.b),
                y_shift_per_unit_of_c=0.0,
            ), candidate.id


@pytest.mark.parametrize("formula", _PUBLISHED_FORMULAS_WITHOUT_X_SHIFT, ids=lambda formula: formula.label)
def test_published_formula_without_x_shift_calibrates_only_with_its_own_effect(formula, mc_tuples):
    """A published formula declares another effect of ``c`` than the shift along x only where c-range calibration
    rejects the shift along x for at least 1 of its candidates and accepts the formula's own effect for that
    candidate, as category 1's rule allows.

    At ``c = 0``, a published formula is the published function, whatever its effect of ``c``, so
    ``f(x - c_scale*c, 0)`` is the function that the formula would have under the shift along x. A candidate that
    calibration rejects with either effect, such as one whose function has no sign change on its interval, does not
    count.

    The test fails when a change of the Monte Carlo tuple set or of calibration lets the shift along x pass, and the
    formula no longer needs its exception.
    """
    # --- arrange / act ----------------
    needs_own_effect = []
    for candidate in formula.build_all_candidates():
        c_scale = PublishedTestProblems.c_scale(candidate.a, candidate.b)

        def xc_fun_with_x_shift(x, c, xc_fun=candidate.xc_fun, c_scale=c_scale):
            """Return the candidate's function at ``c = 0``, shifted along x by ``c_scale*c``."""
            return xc_fun(x - c_scale * c, 0.0)

        verdict_with_x_shift = calibrate_c_range(xc_fun_with_x_shift, candidate.a, candidate.b, mc_tuples=mc_tuples)
        verdict_with_own_effect = calibrate_c_range(candidate.xc_fun, candidate.a, candidate.b, mc_tuples=mc_tuples)
        needs_own_effect.append(isinstance(verdict_with_x_shift, str) and not isinstance(verdict_with_own_effect, str))

    # --- assert -----------------------
    assert any(needs_own_effect)


@pytest.mark.parametrize(
    "effect_of_c, expected",
    [
        (ShiftsXOrY(x_shift_per_unit_of_c=1.0), "shifts x"),
        (ShiftsXOrY(y_shift_per_unit_of_c=1.0), "adds to f"),
        (ScalesX(), "scales x"),
    ],
)
def test_effect_of_c_name_names_each_effect_of_category_1(effect_of_c, expected):
    """`_effect_of_c_name` gives each effect of ``c`` of `PublishedTestProblems.effect_of_c_types` its name in
    `_effects_of_c_followed`."""
    assert _effect_of_c_name(effect_of_c) == expected


@pytest.mark.parametrize("effect_of_c", [ShiftsOrStretchesX(), ShiftsSinePhase()])
def test_effect_of_c_name_rejects_an_effect_that_effects_of_c_followed_does_not_detect(effect_of_c):
    """`_effect_of_c_name` raises `ValueError` for `ShiftsOrStretchesX`, which `PublishedTestProblems.effect_of_c_types`
    does not hold, and for `ShiftsSinePhase`, which a comparison with the formula at ``c = 0`` does not show."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="does not detect"):
        _effect_of_c_name(effect_of_c)


@pytest.mark.parametrize("formula", _CATEGORY_1_FORMULAS, ids=lambda formula: formula.label)
def test_category_1_formula_c_scale_is_power_of_10_nearest_interval_width(formula):
    """A formula of category 1 that shifts x multiplies ``c`` by ``PublishedTestProblems.c_scale`` of its interval.

    The test reads the factor from the code of ``parametrized_fun``, because a test that compares shifted values
    cannot see a number that is 1 float step off, such as ``0.09999999999999999`` for ``0.1``: the shifted x-values
    round to the same float. A formula that declares another effect of ``c`` than the shift along x has no ``c_scale``
    factor in its code.
    """
    # --- arrange ----------------------
    tree = ast.parse(textwrap.dedent(inspect.getsource(type(formula).parametrized_fun)))
    if _declares_x_shift_only(formula):
        shifting_candidates = formula.build_all_candidates()
    else:
        shifting_candidates = []

    # --- act --------------------------
    factors = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.BinOp)
            and isinstance(node.op, ast.Mult)
            and isinstance(node.right, ast.Name)
            and node.right.id == "c"
        ):
            factors.append(node.left)

    # --- assert -----------------------
    if shifting_candidates:
        assert len(factors) == 1
    else:
        assert factors == []
    for candidate in shifting_candidates:
        c_scale = PublishedTestProblems.c_scale(candidate.a, candidate.b)
        if isinstance(factors[0], ast.Name):
            params = dict(zip(candidate.id.param_names, candidate.id.param_values, strict=True))
            assert factors[0].id == "c_scale"
            assert params["c_scale"] == c_scale, candidate.id
        else:
            assert ast.literal_eval(factors[0]) == c_scale, candidate.id


# ==================================================================================================
#  The rules of the final statuses
# ==================================================================================================
@pytest.mark.parametrize(
    "status, field_name",
    [
        ("duplicate", "duplicate_of"),  # a duplicate of a duplicate names the first appearance
        ("new", "derived_from"),  # a row derived from a duplicate names the first appearance too
        ("incomplete", "derived_from"),
    ],
)
def test_decide_final_statuses_names_the_first_appearance(script_modules, status, field_name):
    """A row that names a duplicate, in either field, names that duplicate's first appearance instead."""
    # --- arrange ----------------------
    data_files = script_modules["data_files"]
    automatic_statuses = {
        "s:1": data_files.AutomaticStatus("new", "", "", "", 1),
        "s:2": data_files.AutomaticStatus("duplicate", "structure", "s:1", "", 1),
        "s:3": data_files.AutomaticStatus(status, "structure", "s:2", "", 1),
    }

    # --- act --------------------------
    final_statuses = script_modules["statuses"].decide_final_statuses(automatic_statuses, decisions={})

    # --- assert -----------------------
    assert getattr(final_statuses["s:3"], field_name) == "s:1"


@pytest.mark.parametrize(
    "status, duplicate_of, derived_from, reason, expected_problems",
    [
        ("duplicate", "s:1", "", "", []),
        ("duplicate", "s:2", "", "", ["s:3 is a duplicate of a row that is not new, s:2"]),
        ("duplicate", "", "", "", ["s:3 is duplicate but names no row in duplicate_of"]),
        ("duplicate", "s:1", "s:2", "", ["s:3 is duplicate but names rows in derived_from"]),
        ("new", "s:1", "", "", ["s:3 is new but names rows in duplicate_of"]),
        ("new", "", "s:2", "", []),
        ("incomplete", "", "s:1", "", ["s:3 is incomplete but gives no reason"]),
        ("incomplete", "", "s:1", "no interval", []),
        ("new", "", "s:4", "", ["s:3 names a row that is not earlier, s:4"]),
        ("undecided", "", "", "", ["s:3 needs a decision in decisions.csv"]),
    ],
)
def test_find_problems_checks_each_status(
    script_modules, status, duplicate_of, derived_from, reason, expected_problems
):
    """`find_problems` reports each rule of the statuses that a row breaks, and nothing for a row that breaks none."""
    # --- arrange ----------------------
    final_status_cls = script_modules["data_files"].FinalStatus
    final_statuses = {
        "s:1": final_status_cls("new", "", "", ""),
        "s:2": final_status_cls("incomplete", "", "", "no interval"),
        "s:3": final_status_cls(status, duplicate_of, derived_from, reason),
        "s:4": final_status_cls("new", "", "", ""),
    }

    # --- act --------------------------
    problems = script_modules["statuses"].find_problems(final_statuses, decisions={})

    # --- assert -----------------------
    assert problems == expected_problems


# ==================================================================================================
#  The rules of the formulas
# ==================================================================================================
def test_formulas_table_numbers_sources_and_formulas(script_modules):
    """From an empty committed table, sources are numbered per subcategory in time order, formulas by first row."""
    # --- arrange ----------------------
    rows = _rows_table_lines(script_modules, _FIRST_RUN_LINES)
    formula_decisions = _formula_decisions(script_modules, [("d:3", "d:1")])
    formulas_table_cls = script_modules["formulas"].FormulasTable

    # --- act --------------------------
    formulas_table = formulas_table_cls.build(rows, formula_decisions, formulas_table_cls(()))

    # --- assert -----------------------
    assert [(formula.formula_id, formula.row_ids) for formula in formulas_table.formulas] == [
        ("f1.1.1.1", ("a:1",)),
        ("f1.1.1.2", ("a:3",)),
        ("f1.1.2.1", ("d:1", "d:3")),
        ("f1.1.2.2", ("d:2",)),
        ("f1.2.1.1", ("c:1",)),
    ]


def test_formulas_table_appends_new_ids_and_retires_old_ones(script_modules):
    """A changed survey keeps every committed id, appends new ids, and retires a formula whose row is not `new`."""
    # --- arrange ----------------------
    formula_decisions = _formula_decisions(script_modules, [("d:3", "d:1")])
    first_run_formulas_table = _first_run_formulas_table(script_modules)
    later_lines = [
        ("z:1", "1.1", "new"),  # z is an older source that was added later
        ("a:1", "1.1", "new"),
        ("a:4", "1.1", "new"),  # a:4 is a row that was added between a's rows
        ("a:2", "1.1", "duplicate"),
        ("a:3", "1.1", "duplicate"),  # a:3 is now a duplicate of z:1
        ("b:1", "1.1", "new"),  # b's row became complete, so b gets a number
        ("c:1", "1.2", "new"),
        ("d:1", "1.1", "new"),
        ("d:2", "1.1", "new"),
        ("d:3", "1.1", "new"),
    ]

    # --- act --------------------------
    formulas_table = script_modules["formulas"].FormulasTable.build(
        _rows_table_lines(script_modules, later_lines), formula_decisions, first_run_formulas_table
    )

    # --- assert -----------------------
    assert [(formula.formula_id, formula.row_ids, formula.is_retired) for formula in formulas_table.formulas] == [
        ("f1.1.1.1", ("a:1",), False),
        ("f1.1.1.2", ("a:3",), True),
        ("f1.1.1.3", ("a:4",), False),
        ("f1.1.2.1", ("d:1", "d:3"), False),
        ("f1.1.2.2", ("d:2",), False),
        ("f1.1.3.1", ("z:1",), False),
        ("f1.1.4.1", ("b:1",), False),
        ("f1.2.1.1", ("c:1",), False),
    ]


def test_formulas_table_reactivates_a_retired_formula(script_modules):
    """A retired formula whose rows are `new` again becomes active again with its own id."""
    # --- arrange ----------------------
    formulas_table_cls = script_modules["formulas"].FormulasTable
    formula_decisions = _formula_decisions(script_modules, [("d:3", "d:1")])
    first_run_formulas_table = _first_run_formulas_table(script_modules)
    a3_duplicate_lines = [
        (row_id, subcategory, "duplicate" if row_id == "a:3" else status)
        for row_id, subcategory, status in _FIRST_RUN_LINES
    ]
    a3_retired_formulas_table = formulas_table_cls.build(
        _rows_table_lines(script_modules, a3_duplicate_lines), formula_decisions, first_run_formulas_table
    )

    # --- act --------------------------
    formulas_table = formulas_table_cls.build(
        _rows_table_lines(script_modules, _FIRST_RUN_LINES), formula_decisions, a3_retired_formulas_table
    )

    # --- assert -----------------------
    assert formulas_table == first_run_formulas_table


@pytest.mark.parametrize(
    "lines, decided_row_id_groups, expected_problems",
    [
        # A decision joins 2 committed formulas.
        (_FIRST_RUN_LINES, [("d:1", "d:2", "d:3")], ["the formula of d:1 would join f1.1.2.1, f1.1.2.2"]),
        # A removed decision splits a committed formula.
        (
            _FIRST_RUN_LINES,
            [],
            ["the formula of d:1 would split from f1.1.2.1", "the formula of d:3 would split from f1.1.2.1"],
        ),
        # A row no longer exists.
        (
            [line for line in _FIRST_RUN_LINES if line[0] != "d:2"],
            [("d:3", "d:1")],
            ["f1.1.2.2 names a row that no longer exists, d:2"],
        ),
        # A source moved to another subcategory.
        (
            [
                (row_id, "1.1" if row_id == "c:1" else subcategory, status)
                for row_id, subcategory, status in _FIRST_RUN_LINES
            ],
            [("d:3", "d:1")],
            ["the source of f1.2.1.1 is now in another subcategory"],
        ),
    ],
)
def test_formulas_table_stops_on_a_change_of_an_id(script_modules, lines, decided_row_id_groups, expected_problems):
    """`FormulasTable.build` raises `FormulaIdChangeError` with every change that would change a committed id."""
    # --- arrange ----------------------
    formulas_module = script_modules["formulas"]
    first_run_formulas_table = _first_run_formulas_table(script_modules)

    # --- act --------------------------
    with pytest.raises(formulas_module.FormulaIdChangeError) as error:
        formulas_module.FormulasTable.build(
            _rows_table_lines(script_modules, lines),
            _formula_decisions(script_modules, decided_row_id_groups),
            first_run_formulas_table,
        )

    # --- assert -----------------------
    assert error.value.problems == expected_problems


@pytest.mark.parametrize(
    "later_lines, decided_row_id_groups, expected_formulas",
    [
        # A row of d's 2-row formula is a duplicate now: the formula keeps its id with 1 row.
        (
            [
                (row_id, subcategory, "duplicate" if row_id == "d:3" else status)
                for row_id, subcategory, status in _FIRST_RUN_LINES
            ],
            [("d:3", "d:1")],
            [("f1.1.2.1", ("d:1",), False), ("f1.1.2.2", ("d:2",), False)],
        ),
        # A row that became `new` joins d's formula through a decision: the formula keeps its id with 3 rows.
        (
            [*_FIRST_RUN_LINES, ("d:4", "1.1", "new")],
            [("d:3", "d:1", "d:4")],
            [("f1.1.2.1", ("d:1", "d:3", "d:4"), False), ("f1.1.2.2", ("d:2",), False)],
        ),
    ],
)
def test_formulas_table_keeps_the_id_of_a_formula_whose_rows_change(
    script_modules, later_lines, decided_row_id_groups, expected_formulas
):
    """A formula whose rows shrink or grow, without joining another formula, keeps its id."""
    # --- arrange ----------------------
    first_run_formulas_table = _first_run_formulas_table(script_modules)

    # --- act --------------------------
    formulas_table = script_modules["formulas"].FormulasTable.build(
        _rows_table_lines(script_modules, later_lines),
        _formula_decisions(script_modules, decided_row_id_groups),
        first_run_formulas_table,
    )

    # --- assert -----------------------
    d_formulas = [
        (formula.formula_id, formula.row_ids, formula.is_retired)
        for formula in formulas_table.formulas
        if formula.source_id == "d"
    ]
    assert d_formulas == expected_formulas


def test_formulas_table_keeps_a_retired_id_that_a_person_resolved(script_modules):
    """A retired line keeps its id from being given again, also when another formula holds its rows or they are gone."""
    # --- arrange ----------------------
    formulas_module = script_modules["formulas"]
    formulas_table_line_cls = formulas_module.FormulasTableLine
    no_function_decision = script_modules["data_files"].FunctionDecision()
    # a person resolved the join of f1.1.2.1 and f1.1.2.2: f1.1.2.1 holds d:1, d:2 and d:3, f1.1.2.2 is retired, and
    # the formula of a removed row x:1 was retired too
    resolved_table = formulas_module.FormulasTable(
        (
            formulas_table_line_cls((1, 1, 1, 1), "a", ("a:1",), no_function_decision, is_retired=False),
            formulas_table_line_cls((1, 1, 1, 2), "a", ("a:3",), no_function_decision, is_retired=False),
            formulas_table_line_cls((1, 1, 1, 3), "a", ("a:9",), no_function_decision, is_retired=True),
            formulas_table_line_cls((1, 1, 2, 1), "d", ("d:1", "d:2", "d:3"), no_function_decision, is_retired=False),
            formulas_table_line_cls((1, 1, 2, 2), "d", ("d:2",), no_function_decision, is_retired=True),
            formulas_table_line_cls((1, 2, 1, 1), "c", ("c:1",), no_function_decision, is_retired=False),
        )
    )
    later_lines = [*_FIRST_RUN_LINES, ("a:4", "1.1", "new"), ("d:4", "1.1", "new")]

    # --- act --------------------------
    formulas_table = formulas_module.FormulasTable.build(
        _rows_table_lines(script_modules, later_lines),
        _formula_decisions(script_modules, [("d:1", "d:2", "d:3")]),
        resolved_table,
    )

    # --- assert -----------------------
    appended = [formula for formula in formulas_table.formulas if formula not in resolved_table.formulas]
    assert [(formula.formula_id, formula.row_ids) for formula in appended] == [
        ("f1.1.1.4", ("a:4",)),
        ("f1.1.2.3", ("d:4",)),
    ]


@pytest.mark.parametrize(
    "lines, expected_message",
    [
        (["f1.1.1.1,active,zz,a:1,,,"], "a formula names a row of another source than its source_id"),
        (["f1.1.1.1,active,a"], "the line of f1.1.1.1 does not have 7 fields"),
        (["f1.1.1.1,active,a,a:1,,,", "f1.1.1.2,active,a,a:1,,,"], "a row is in more than 1 active formula"),
        (["f1.1.1.1,active,a,a:1,,,", "f1.1.1.1,retired,a,a:2,,,"], "an id is in more than 1 line"),
        (["f1.1.1.1,active,a,a:1,,,", "f1.1.1.2,active,b,b:1,,,"], "a source number belongs to more than 1 source"),
        (["f1.1.1.1,active,a,a:1,,,", "f1.1.2.1,active,a,a:2,,,"], "a source has more than 1 number in 1 subcategory"),
        (["g1.1.1.1,active,a,a:1,,,"], "the line of g1.1.1.1 breaks the format"),
    ],
)
def test_formulas_table_read_rejects_a_broken_file(script_modules, tmp_path, lines, expected_message):
    """`FormulasTable.read` raises `DataFileError` for each way that a file, such as one edited by hand, can break."""
    # --- arrange ----------------------
    path = tmp_path / "formulas.csv"
    path.write_text("\n".join(["formula_id,status,source_id,row_ids,variable_change,f,parameters", *lines]) + "\n")

    # --- act / assert -----------------
    with pytest.raises(script_modules["data_files"].DataFileError, match=re.escape(expected_message)):
        script_modules["formulas"].FormulasTable.read(path)


def test_source_with_a_repeated_key_is_rejected(script_modules, tmp_path):
    """A source file that gives 2 rows the same key raises `DataFileError`, so that no row id depends on position."""
    # --- arrange ----------------------
    path = tmp_path / "2000_a.toml"
    path.write_text(
        """title = 'A (2000): a'
reference = 'A (2000).'
year = 2000
subcategory = '1.1'
where_in_source = 'Table 1'
transcribed_from = 'the article'
rows_summary = '2 rows'

[[rows]]
key = '3'
f = 'sin(x)'

[[rows]]
key = '3'
f = 'cos(x)'
"""
    )

    # --- act / assert -----------------
    with pytest.raises(script_modules["data_files"].DataFileError, match="is in more than 1 row"):
        script_modules["data_files"].Source.from_toml_file(path)


def test_formulas_table_read_of_a_missing_file_is_empty(script_modules, tmp_path):
    """Without `formulas.csv`, `FormulasTable.read` returns an empty table."""
    # --- arrange / act ----------------
    formulas_table = script_modules["formulas"].FormulasTable.read(tmp_path / "formulas.csv")

    # --- assert -----------------------
    assert formulas_table.formulas == ()


@pytest.mark.parametrize(
    "row_ids, expected_problems",
    [
        (("s:1", "s:3"), []),
        (("s:1", "s:2"), ["formula_decisions.csv names a row that is not new, s:2"]),
        (("s:1", "s:9"), ["formula_decisions.csv names an unknown row, s:9"]),
        (("s:1", "t:1"), ["formula_decisions.csv joins rows of 2 sources, s:1"]),
    ],
)
def test_formula_decision_find_problems(script_modules, row_ids, expected_problems):
    """`FormulaDecision.find_problems` reports each row that a formula may not hold, and nothing for allowed rows."""
    # --- arrange ----------------------
    data_files = script_modules["data_files"]
    formula_decision = data_files.FormulaDecision(
        row_ids, data_files.FunctionDecision(), "the same function on another interval"
    )
    status_by_row_id = {"s:1": "new", "s:2": "duplicate", "s:3": "new", "t:1": "new"}

    # --- act --------------------------
    problems = formula_decision.find_problems(status_by_row_id)

    # --- assert -----------------------
    assert problems == expected_problems


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _rows_table_lines(script_modules, lines):
    """Return a row of `rows.csv` for each (row id, subcategory, final status) of `lines`, in the same order."""
    data_files = script_modules["data_files"]
    return [
        data_files.RowsTableLine(
            row_id,
            2000,
            subcategory,
            "x",
            "",
            "",
            "[0, 1]",
            data_files.AutomaticStatus(status, "", "", "", 1),
            data_files.FinalStatus(status, "", "", ""),
        )
        for row_id, subcategory, status in lines
    ]


def _formula_decisions(script_modules, decided_row_id_groups):
    """Return a formula decision for each tuple of row ids of `decided_row_id_groups`."""
    data_files = script_modules["data_files"]
    return [
        data_files.FormulaDecision(row_ids, data_files.FunctionDecision(), "the same function on another interval")
        for row_ids in decided_row_id_groups
    ]


def _first_run_formulas_table(script_modules):
    """Return the formulas that `_FIRST_RUN_LINES` give from an empty committed table, with d:1 and d:3 in 1 formula."""
    formulas_table_cls = script_modules["formulas"].FormulasTable
    return formulas_table_cls.build(
        _rows_table_lines(script_modules, _FIRST_RUN_LINES),
        _formula_decisions(script_modules, [("d:3", "d:1")]),
        formulas_table_cls(()),
    )


def _effect_of_c_name(effect_of_c: EffectOfC) -> str:
    """Return the name in `_effects_of_c_followed` of the effect of `effect_of_c`.

    Raises:
        ValueError: If `_effects_of_c_followed` does not detect the effect: an effect that
            `PublishedTestProblems.effect_of_c_types` does not hold, or `ShiftsSinePhase`.
    """
    match effect_of_c:
        case ShiftsXOrY(y_shift_per_unit_of_c=None):
            return "shifts x"
        case ShiftsXOrY(x_shift_per_unit_of_c=None):
            return "adds to f"
        case ScalesX():
            return "scales x"
        case _:
            raise ValueError(f"_effects_of_c_followed does not detect {effect_of_c!r}.")


def _effects_of_c_followed(candidate, c):
    """Return the names of the effects of ``c`` that a test problem follows at `c`.

    The effects are those of `PublishedTestProblems.effect_of_c_types` that a comparison with the formula at ``c = 0``
    detects, which excludes `ShiftsSinePhase`. For each effect,
    `_effects_of_c_followed` compares the value at `c` with a value at ``c = 0``. Evaluating the formula at ``c = 0``
    repeats the formula's own float arithmetic, so the 2 values are equal exactly where the formula has that effect:

    - "shifts x": it subtracts ``c_scale*c`` from x, as the formula does;
    - "adds to f": the formula adds ``c`` as its last operation;
    - "scales x": it scales x with the formula's own operations; only for an interval right of 0.

    The x-value lies at 0.6 of the interval, in log scale for "scales x", so that the shifted or scaled x-values stay in
    the interval for every `c` between -0.1 and 0.1. ``c_scale`` is at most about 3.2 times the interval's width, so a
    shift moves x by at most about 0.32 of the width; a scaling moves x by at most 0.1 of the interval's width in log
    scale.
    """
    a, b = candidate.a, candidate.b
    x_linear = a + 0.6 * (b - a)
    # each effect maps to a tuple of:
    # - the x-value;
    # - the x-value at c = 0 that gives the same function value;
    # - the offset to add to the value at c = 0.
    comparisons = {
        "shifts x": (x_linear, x_linear - PublishedTestProblems.c_scale(a, b) * c, 0.0),
        "adds to f": (x_linear, x_linear, c),
    }
    if a > 0.0:
        x_log = a * (b / a) ** 0.6
        comparisons["scales x"] = (x_log, x_log * math.exp(-c * math.log(b / a)), 0.0)
    followed = set()
    for name, (x, x_at_c_0, offset) in comparisons.items():
        try:
            is_followed = candidate.xc_fun(x, c) == candidate.xc_fun(x_at_c_0, 0.0) + offset
        except (ArithmeticError, ValueError):
            # outside a function's domain, Python's math raises where numba-compiled code returns NaN
            is_followed = False
        if is_followed:
            followed.add(name)
    return followed
