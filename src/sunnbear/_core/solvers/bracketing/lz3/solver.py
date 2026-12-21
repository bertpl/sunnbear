"""`LZ3` implements Le's algorithm LZ3, which interpolates and extrapolates linearly, or bisects."""

import math

from sunnbear._core.solvers.core import Solver, SolveState
from sunnbear._core.solvers.core.stopping import interval_root_if_converged


class LZ3(Solver):
    """`LZ3` implements the algorithm LZ3 of Le (1985), following the numbered steps of the paper's section 4.

    The method keeps 3 x-values:

    - ``x1`` and ``x2``, the interval bounds, where ``f`` has opposite signs, with ``x2`` the newest x-value;
    - ``x3``, the interval bound that ``x2`` replaced.

    Each iteration computes the roots of 2 straight lines:

    - ``p``, the root of the line through ``f`` at ``x1`` and ``x2``;
    - ``q``, the root of the line through ``f`` at ``x2`` and ``x3``, or ``x1`` where that root lies outside the
      interval.

    Where ``f`` is convex or concave, its root lies between ``p`` and ``q``, so the iteration evaluates the middle of
    ``p`` and ``q``. It evaluates the interval's midpoint ``z`` instead in 3 cases:

    - **after 2 failures in a row,** where a failure is an iteration that leaves the interval wider than 0.6 times its
      previous width. Bisecting then limits a solve to about 3 times bisection's evaluations.
    - **after an iteration that shows an inflection point of f near the root.** An iteration shows one if it
      replaced ``x1`` and the line through ``f`` at the 2 new interval bounds has its root outside the range between
      that iteration's ``p`` and ``q``. Where ``f`` is convex or concave, this cannot happen.
    - **where rounding or overflow** places the middle of ``p`` and ``q`` outside the interval, or makes it NaN.

    After each iteration, the solve ends once the interval is at most ``2*xtol`` wide, or once ``f`` is 0 at an
    interval bound. The solve returns that bound, or else the interval's midpoint, which then lies within ``xtol`` of a
    root.

    Each new x-value lies at least a distance ``delta_0 = xtol`` from both interval bounds.

    `LZ3` deviates from the paper as follows:

    - **Stopping criterion:** the paper also stops once ``|f|`` at an interval bound is at most a tolerance ``eps_y``,
      and advises against stopping on the interval's width. `LZ3` stops only on the width, or where ``f`` is 0 at an
      interval bound, because only these guarantee a result within ``xtol`` of a root.
    - **Minimum distance from the interval bounds:** the paper sets ``delta_0 = eps*(1 + |u|)``, with
      ``u`` the interval bound with the smaller ``|f|`` and ``eps`` a machine-dependent tolerance; `LZ3` sets
      ``delta_0 = xtol``, half the width at which the solve ends.
    - **Return value:** the paper returns ``u``; `LZ3` returns the interval's midpoint, unless ``f`` is 0 at an
      interval bound.

    The paper leaves these details open, and `LZ3` fills them in as follows:

    - **The first 3 x-values:** `LZ3` starts from the interval bounds and the midpoint.
    - **The first iteration** follows no iteration that could show an inflection point, so `LZ3` assumes none.

    `LZ3` tracks a third x-value besides the 2 interval bounds, so it writes its own loop, not `BracketingSolver`'s.

    References:
        - Le, D. (1985). Three new rapidly convergent algorithms for finding a zero of a function. SIAM Journal on
          Scientific and Statistical Computing 6(1), 193-208. `LZ3` follows the paper's description of the algorithm,
          and the test suite compares `LZ3` with the paper's Tables 1 to 6. https://doi.org/10.1137/0906016
    """

    name = "lz3"
    is_bracketing = True
    version = 1

    def _solve(self, state: SolveState) -> float:  # noqa: C901 — helpers would break the step-by-step match with the paper
        """Run the paper's steps 3.1 to 3.4 until `_root_if_converged` returns a root estimate, and return it.

        Each iteration:

        - tests the stopping criterion, and updates the number of failures in a row;
        - computes the roots ``p`` and ``q`` of the 2 lines;
        - evaluates ``f`` at the new x-value ``w``;
        - updates the 3 x-values, and tests for an inflection point.

        The variables keep the paper's names, so that the code can be compared with the paper step by step.

        No division is by 0, as long as ``xtol`` exceeds the float spacing at the interval bounds:

        - the 3 x-values are distinct, because every ``w`` lies at least ``delta_0`` inside the interval;
        - ``p`` is computed from the values of ``f`` at ``x1`` and ``x2``, which have opposite signs;
        - ``h``, the root of the line through ``f`` at ``x2`` and ``w``, is computed only where ``f`` has opposite signs
          there;
        - ``q`` is computed from ``f2`` and ``f3``, the values of ``f`` at ``x2`` and ``x3``, only where
          ``|f3| > |f2|``: the condition in step 3.2 implies this, because ``x3`` lies farther from ``x1`` than ``x2``
          does.
        """
        # --- initialization ---------------------
        # Besides the variables of the class docstring, the loop uses these, with the paper's names:
        # - f1, f2, f3 and fw, the values of f at x1, x2, x3 and w;
        # - d, the interval's width, and e, its previous value;
        # - k, the number of failures in a row;
        # - j, which is 1 after an iteration that shows an inflection point, and 0 otherwise;
        # - w, the new x-value;
        # - v, the interval bound closest to w;
        # - h, the root of the line through f at x2 and w.
        interval = state.interval
        a, fa, b, fb = interval.a, interval.fa, interval.b, interval.fb
        xtol_doubled = 2.0 * state.xtol
        x2 = 0.5 * (a + b)
        f2 = state.f(x2)
        state.x_best = x2
        if (fa > 0.0) == (f2 > 0.0):
            x1, f1 = b, fb
            x3, f3 = a, fa
        else:
            x1, f1 = a, fa
            x3, f3 = b, fb
        # The midpoint halved the interval, so the first iteration follows no failure.
        d = abs(a - b)
        k = 0
        j = 0

        while True:
            # --- step 3.1: stopping, failures ---
            x_root = self._root_if_converged(x1, f1, x2, f2, xtol_doubled)
            if x_root is not None:
                return x_root
            z = x1 + 0.5 * (x2 - x1)
            e, d = d, abs(x1 - x2)
            if d <= 0.6 * e:
                k = 0
            else:
                k += 1

            # --- step 3.2: roots of 2 lines -----
            p = x2 - f2 * (x1 - x2) / (f1 - f2)
            # The condition holds where the line through f at x2 and x3 has its root between x1 and x2.
            if abs(f3 / (x3 - x1)) > abs(f2 / d):
                q = x2 - f2 * (x3 - x2) / (f3 - f2)
            else:
                q = x1

            # --- step 3.3: new x-value w --------
            w = p + 0.5 * (q - p)
            # Only rounding or overflow can place w outside the interval; w is NaN where p and q overflow.
            is_inside_interval = min(x1, x2) <= w <= max(x1, x2)
            # k never exceeds 2, because the bisection at k = 2 halves the interval, which resets k to 0.
            if k == 2 or j == 1 or not is_inside_interval:
                w = z
            else:
                if abs(w - x1) < abs(w - x2):
                    v = x1
                else:
                    v = x2
                delta_0 = self._delta_0(v, state.xtol)
                if abs(w - v) < delta_0:
                    w = v + math.copysign(delta_0, z - v)
            fw = state.f(w)
            state.x_best = w

            # --- step 3.4: reduced interval -----
            j = 0
            if (fw > 0.0) != (f1 > 0.0):
                x3, f3 = x2, f2
            else:
                h = x2 - f2 * (w - x2) / (fw - f2)
                # Where f is convex or concave, h lies between p and q, so an h outside that range shows an inflection
                # point.
                if h < min(p, q) or h > max(p, q):
                    j = 1
                x3, f3 = x1, f1
                x1, f1 = x2, f2
            x2, f2 = w, fw

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _root_if_converged(x1: float, f1: float, x2: float, f2: float, xtol_doubled: float) -> float | None:
        """Return the root estimate if the solve ends at these interval bounds, or ``None`` if it continues.

        The test suite overrides this method with the stopping criterion behind the paper's published evaluation counts.
        """
        return interval_root_if_converged(x1, f1, x2, f2, xtol_doubled)

    @staticmethod
    def _delta_0(v: float, xtol: float) -> float:
        """Return ``delta_0``, the minimum distance between a new x-value and the closest interval bound ``v``.

        The test suite overrides this method with a value that grows with the magnitude of the bound, as the paper's
        ``delta_0`` does.
        """
        return xtol
