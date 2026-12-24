"""This category holds the test problems of published sources, grouped by kind of source, then by source."""

import math
from typing import ClassVar

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.problems.presentation import EffectOfC, ScalesX, ShiftsSinePhase, ShiftsXOrY

from . import (
    c01_articles_of_sunnbear_s_solvers,
    c02_articles_of_other_solvers,
    c03_public_benchmark_suites,
    c04_books,
    c05_other_publications,
    c99_modified_published_test_problems,
)


class PublishedTestProblems(FormulaCategory):
    """`PublishedTestProblems` is the top-level category of formulas taken from published sources.

    Each test problem of this category is a root-bracketing problem on its interval, whatever the source uses the
    function for, such as finding every root in an interval, minimizing the function, or iterating to a fixed point.

    A test problem belongs to the category of the publication that printed it first, even where later publications
    repeat it. The test problems of 1 function stay together, where a function is what a publication prints under 1
    label:

    - If a publication is the first to print at least 1 test problem of a function, all test problems of that function
      belong to that publication, including those that repeat an earlier publication's.
    - If all test problems of a function repeat those of earlier publications, the function gets no formula in the
      category of the publication that repeats them: each test problem belongs to the publication that printed it first.

    A formula may merge several functions of 1 publication that differ only in the values of some constants. The
    merging does not change where a test problem belongs.

    When the category is renumbered, the publications of each subcategory are sorted by the date on which each was
    first available to the public, then by citation key. That date is the ``available-date`` of the publication's
    CSL-JSON item, otherwise its ``issued``, otherwise its ``accessed``.

    Each formula outside subcategory 1.99 evaluates its published function at ``x - c_scale*c``, so that ``c`` shifts
    the function along x, and at ``c = 0`` the formula is the published function.

    ``c_scale`` is the power of 10 nearest the width of the formula's interval on a log scale.

    A shift along x keeps the function's shape around its root; a shift of its values, ``f(x) - c``, would turn a
    multiple root into a simple one.

    The width of the formula's interval ``[a, b]`` therefore lies between about 0.32 and 3.2 times ``c_scale``, and the
    values of ``c`` that keep a root inside the interval span a range whose length lies between about 0.3 and 3.

    A power of 10 shows a reader that the scale's exact value does not matter: the benchmark suite pipeline calibrates
    the range of ``c`` of each test problem, whatever its scale.

    - A formula that shifts x and has 1 interval writes ``c_scale`` as a number.
    - A formula that shifts x and has several intervals takes ``c_scale`` as a parameter after ``a`` and ``b``, and
      each parameter tuple holds the ``c_scale`` of its own interval, so that ``parametrized_fun`` does not compute
      the scale on every call.

    A formula of category 1, including one of subcategory 1.99, declares in its presentation's `effect_of_c` an
    instance of 1 of the `EffectOfC` subclasses in `effect_of_c_types`:

    - `ShiftsXOrY`, either with a shift along x of ``c_scale`` per unit of ``c``, by the rule above, or with a shift
      along y of 1 per unit of ``c``, where the formula adds ``c`` to the function's value and does not shift x;
    - `ScalesX`: the formula keeps its interval ``[a, b]`` and evaluates the function at ``x*exp(-c*ln(b/a))``, so that
      the root moves by the factor ``(b/a)**c`` and never reaches 0;
    - `ShiftsSinePhase`: the formula subtracts ``c`` from the argument of the function's sine.

    A formula outside subcategory 1.99 declares another effect than the shift along x only where c-range calibration
    rejects the shift along x for at least 1 of its parameter tuples. Such a formula:

    - applies that effect to all its tuples, and takes no ``c_scale``;
    - states the effect, and why the shift along x fails, in its docstring;
    - is still the published function at ``c = 0``, so it is not a modified test problem and stays outside subcategory
      1.99.

    Subcategory 1.99 holds modified versions of the published test problems that do not satisfy the benchmark suite
    inclusion conditions; a formula of subcategory 1.99 that shifts x takes ``c_scale`` from its own interval.
    """

    number = (1,)
    name = "Published test problems"
    description = (
        "The test problems come from articles on root-finding methods, public benchmark suites and books on numerical "
        r"analysis. A formula that shifts its function along the x-axis evaluates the function at $\x - s \c$, with $s$"
        " the width of each published interval, rounded to the nearest power of 10 on a log scale. Where such a shift "
        r"does not work, $\c$ instead adds to the function's value, scales x or shifts the phase of a sine."
    )
    is_builtin_only = True
    effect_of_c_types: ClassVar[tuple[type[EffectOfC], ...]] = (ShiftsXOrY, ScalesX, ShiftsSinePhase)

    @staticmethod
    def c_scale(a: float, b: float) -> float:
        """Return the ``c_scale`` of the interval ``[a, b]``: the power of 10 nearest its width on a log scale."""
        return 10.0 ** round(math.log10(b - a))
