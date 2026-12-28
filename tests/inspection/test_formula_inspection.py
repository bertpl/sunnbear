"""`FormulaInspection` gathers what a reader sees of a formula from its presentation, its recipes and the registry."""

import pytest

from sunnbear._core.inspection import FormulaInspection, RecipeKind
from sunnbear._core.problems.core import (
    Formula,
    FormulaRegistry,
    ParamAxis,
    ParamConditionsEnum,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import (
    CurveShiftsPerUnitOfC,
    FormulaLatex,
    ParamDescription,
    ParamPresentation,
    ScalesX,
    ShiftsXOrY,
)
from tests.problems.helpers.example_formulas import ExampleCubic
from tests.problems.helpers.presentations import define_presentation


class _LineParamConditions(ParamConditionsEnum):
    """`_LineParamConditions` holds the condition on the parameter of the line formula."""

    N_IS_NOT_0 = r"$\param{n} \ne 0$"


@pytest.fixture
def line_cls(isolated_formula_registry) -> type[Formula]:
    """Define and return the formula of the line ``x - c/n``, without a presentation."""

    class ShiftedLine(Formula):
        """This formula is the line ``x - c/n``; each test that needs a presentation defines it."""

        number = (99, 905)
        name = "Shifted line"
        param_names = ("n",)
        jit = False

        @staticmethod
        def parametrized_fun(x: float, c: float, n: float) -> float:
            """Return ``x - c/n``."""
            return x - c / n

        def interval_bounds(self, n: float) -> tuple[float, float]:
            """Return the interval ``[-1, 1]``."""
            return (-1.0, 1.0)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return the single value ``n = 2``, in a recipe without a summary."""
            return (ParamProductGrid(axes=(ParamAxis("n", 2.0, 2.0, 1.0),)),)

    return ShiftedLine


# ==================================================================================================
#  The formula and its origin
# ==================================================================================================
def test_a_formula_without_a_presentation_cannot_be_inspected(line_cls):
    """Building the inspection of a formula that has no presentation raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="has no presentation"):
        FormulaInspection(line_cls())


def test_inspection_gives_the_formula_and_its_category():
    """The inspection gives its formula and the registry's category for it, and no publication or location for a
    formula that no publication gives."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(ExampleCubic.number)

    # --- act --------------------------
    inspection = FormulaInspection(formula)

    # --- assert -----------------------
    assert inspection.formula is formula
    assert inspection.category is FormulaRegistry.category_of(formula)
    assert inspection.publication is None
    assert inspection.location_in_publication is None


def test_inspection_gives_the_publication_and_the_location_in_it():
    """For a formula of category 1, the inspection gives the registry's publication and the declared location."""
    # --- arrange ----------------------
    formula = next(formula for formula in FormulaRegistry.formulas() if formula.number[0] == 1)

    # --- act --------------------------
    inspection = FormulaInspection(formula)

    # --- assert -----------------------
    assert inspection.publication is FormulaRegistry.publication_of(formula)
    assert inspection.publication is not None
    assert inspection.location_in_publication is not None


@pytest.mark.parametrize("stable_id", ["k7f3q2ma", None])
def test_inspection_gives_the_stable_id(line_cls, monkeypatch, stable_id):
    """The inspection gives the formula's stable id, or None for a formula without one."""
    # --- arrange ----------------------
    define_presentation(line_cls)
    monkeypatch.setattr(line_cls, "stable_id", stable_id)

    # --- act / assert -----------------
    assert FormulaInspection(line_cls()).stable_id == stable_id


# ==================================================================================================
#  LaTeX and texts
# ==================================================================================================
def test_inspection_gives_the_rendered_latex_and_texts(line_cls):
    """Every text of the inspection has the parameters' symbols in place of their placeholders."""
    # --- arrange ----------------------
    line_cls.param_conditions = (_LineParamConditions,)
    define_presentation(
        line_cls,
        param_presentations=(ParamPresentation("n", latex_symbol=r"\nu", meaning=r"The divisor, $\param{n}$."),),
        expression=r"\x - \c / \param{n}",
        summary=r"A line, shifted by $\c / \param{n}$.",
        notes=(r"A note on $\param{n}$.",),
    )

    # --- act --------------------------
    inspection = FormulaInspection(line_cls())

    # --- assert -----------------------
    assert inspection.param_descriptions == (
        ParamDescription(name="n", latex_symbol=r"\nu", meaning=r"The divisor, $\prm{n}{\nu}$."),
    )
    assert inspection.latex_with_symbols == FormulaLatex(
        definitions=(), expression=r"\x - \c / \prm{n}{\nu}", interval="[-1, 1]"
    )
    assert inspection.latex_with_values((2.0,)).expression == r"\x - \c / \prm{n}{2}"
    assert inspection.summary == r"A line, shifted by $\c / \prm{n}{\nu}$."
    assert inspection.notes == (r"A note on $\prm{n}{\nu}$.",)
    assert inspection.param_condition_notes == (r"$\prm{n}{\nu} \ne 0$",)


def test_inspection_describes_each_recipe():
    """The inspection gives each recipe with its kind, its rendered summary and its axes' texts."""
    # --- act --------------------------
    (recipe_description,) = FormulaInspection(ExampleCubic()).recipe_descriptions

    # --- assert -----------------------
    assert recipe_description.kind is RecipeKind.PRODUCT_GRID
    assert recipe_description.summary == r"The sweep of $\prm{p1}{p_1}$ from 0 to 1."
    assert recipe_description.subset_summary is None
    (axis_description,) = recipe_description.axis_descriptions
    assert axis_description.param_name == "p1"
    assert axis_description.values_label == r"$0 \rightarrow 1$"


def test_inspection_describes_a_recipe_without_a_summary(line_cls):
    """A recipe without a summary has the summary None in its description."""
    # --- arrange ----------------------
    define_presentation(line_cls)

    # --- act --------------------------
    (recipe_description,) = FormulaInspection(line_cls()).recipe_descriptions

    # --- assert -----------------------
    assert recipe_description.summary is None


# ==================================================================================================
#  Effect of c
# ==================================================================================================
def test_inspection_gives_the_effect_of_c_that_the_presentation_declares():
    """The inspection gives the `effect_of_c` object that the formula's presentation declares."""
    # --- act / assert -----------------
    assert FormulaInspection(ExampleCubic()).effect_of_c == ShiftsXOrY(y_shift_per_unit_of_c=-1.0)


@pytest.mark.parametrize(
    "effect_of_c, expected",
    [
        (
            ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 1 / n),
            CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.5, y_shift_per_unit_of_c=0.0),
        ),
        (ScalesX(), None),
    ],
)
def test_the_curve_shifts_take_the_given_parameter_values(line_cls, effect_of_c, expected):
    """The inspection evaluates the shift that the presentation's `effect_of_c` declares at the given parameter values,
    and returns None where the presentation declares no shifts."""
    # --- arrange ----------------------
    define_presentation(line_cls, effect_of_c=effect_of_c)

    # --- act / assert -----------------
    assert FormulaInspection(line_cls()).compute_curve_shifts_per_unit_of_c((2.0,)) == expected
