"""This category holds pathological classical functions: functions that are rough or singular at every scale.

The pathological classical functions give behaviors absent from the other families:

- **roughness at every scale:** a sum of waves of ever higher frequency, continuous and nowhere differentiable or
  nearly so, so that an interpolating solver gains little on bisection next to the root;
- **a singular function:** continuous and increasing, with derivative 0 almost everywhere, so that the function is
  flat next to almost every x-value and steep next to a few;
- **roots that accumulate at a point:** infinitely many roots, ever closer together toward 0;
- **other pathologies:** vertical tangents at a dense set of x-values, a smooth function whose derivatives of every
  order are 0 at its root, and a derivative that is bounded but not Riemann integrable.

Every formula shifts ``x`` by ``c`` itself, because no formula's interval grows with a parameter.

A formula with a level ``d`` subtracts ``d`` from its function, except `VolterraFunction`, which adds it, because its
``d`` is the value of f on the set where Volterra's function is 0.

**Exact zeros of f.** Where float64 makes f exactly 0 on a band around a root, bisection can stop early at a midpoint
in that band. The formulas avoid such a band by these rules, in this order:

- **a difference of 2 nearly equal values** next to the root is computed in a form without cancellation, such as a sum
  that starts at ``-d``;
- **a band around a single true root** gets the tiny linear term ``eps*(u - r)``, with ``u = x - c``, anchored at that
  root ``r``:

  - **a formula with a level** takes ``eps`` as a parameter, 0 or `TINY_LINEAR_TERM_SLOPE`, and each recipe either
    sets a level ``d`` that moves the root out of the band, at ``eps = 0``, or sets the slope at ``d = 0``. The recipe
    of `MinkowskiQuestionMarkFunction` at dyadic levels sets both, because every dyadic level puts its root at a
    rational, around which f underflows to 0;
  - **a formula without a level** adds the term with the fixed slope `TINY_LINEAR_TERM_SLOPE`, not as a parameter;
- **a function that is 0 on a whole set,** such as the Cantor function minus the value of one of its plateaus, gets
  levels only: a tiny linear term would pick 1 point of that set as the root, and that arbitrary choice would decide
  how hard the test problem is.

Where a reader might expect the tiny linear term and a formula has none, a note of its presentation says why.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_weierstrass_function,
    f02_riemann_non_differentiable_function,
    f03_takagi_landsberg_function,
    f04_cantor_function,
    f05_minkowski_question_mark_function,
    f06_salem_singular_function,
    f07_chirp,
    f08_log_periodic_oscillation,
    f09_pompeiu_function,
    f10_non_analytic_smooth_function,
    f11_volterra_function,
)


class PathologicalClassicalFunctions(FormulaCategory):
    """`PathologicalClassicalFunctions` is the category of classical functions that are rough or singular."""

    number = (2, 8)
    name = "Pathological classical functions"
    description = (
        "Classical functions of analysis that are rough or singular at every scale: sums of waves that are nowhere "
        "differentiable, such as the Weierstrass and Takagi-Landsberg functions; singular functions, increasing with a "
        "derivative of 0 almost everywhere, such as the Cantor function and Minkowski's question-mark function; "
        "oscillations whose roots accumulate at a point; and the functions of Pompeiu and Volterra, and a smooth "
        "function that is not analytic at its root."
    )
