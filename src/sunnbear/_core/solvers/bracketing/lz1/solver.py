"""`LZ1` implements Le's algorithm LZ1: steps past the root of an interpolating parabola, and bisection."""

import math

from sunnbear._core.solvers.core import Solver, SolveState
from sunnbear._core.solvers.core.stopping import interval_root_if_converged


class LZ1(Solver):
    """`LZ1` implements the algorithm LZ1 of Le (1985), following the numbered steps of the paper's section 2.

    The method keeps 3 x-values:

    - ``x1`` and ``x2``, the interval bounds, where ``f`` has opposite signs;
    - ``x3``, an earlier x-value beyond ``x2``, where ``f`` has the same sign as at ``x2``.

    With ``g`` the parabola through the 3 x-values, each iteration determines:

    - ``r``, the root of ``g`` that lies in the interval;
    - whether the previous iteration was a failure, which is an iteration that leaves the interval wider than 2/3 of
      its previous width;
    - the number of good fits in a row, where a fit is good if ``g`` predicts ``f`` well at the new x-value.

    With ``u`` the interval bound with the smaller ``|f|``, and ``z`` the interval's midpoint, each iteration then
    evaluates:

    - **by default,** an x-value that lies farther from ``u`` than ``r`` does, by half the distance between ``r`` and
      the ``r`` of the previous iteration, which the paper calls cushion interpolation;
    - **after 2 good fits,** ``r`` itself, which the paper calls direct interpolation;
    - **after 3 or more good fits,** also ``r``, but ``z`` after a failure;
    - **after a failure with fewer than 2 good fits,** or where the x-value of any case above lies at ``z`` or past it,
      the midpoint ``z``.

    The longer step of cushion interpolation makes it more likely that the root of ``f`` lies between ``u`` and the new
    x-value. Where it does, the next interval is less than half as wide as the current one.

    At most 2 failures follow each other before a bisection, which limits a solve to about 3 times bisection's
    evaluations.

    After each iteration, the solve ends once the interval is at most ``2*xtol`` wide, or once ``f`` is 0 at an
    interval bound. The solve returns that bound, or else the interval's midpoint, which then lies within ``xtol`` of a
    root.

    Each new x-value lies at least a distance ``delta_0 = xtol`` from ``u``, and in cushion interpolation also at least
    1/10 of the interval's width.

    `LZ1` deviates from the paper as follows:

    - **Stopping criterion:** the paper also stops after the third good fit in a row, or once ``|f(u)|`` is at most
      ``min(eps_y, eps)``, with tolerances ``eps_y`` and ``eps``, and advises against relying on the interval's width.
      `LZ1` stops only on the width, or where ``f`` is 0 at an interval bound, because only these guarantee a result
      within ``xtol`` of a root.
    - **After the third good fit,** the paper's solve has ended. `LZ1` continues with direct interpolation as long as
      the fits stay good, and bisects after a failure.
    - **Direct interpolation past the midpoint:** the paper evaluates ``r`` wherever it lies in the interval. `LZ1`
      evaluates ``z`` where ``r`` lies at ``z`` or past it, because ``r`` can coincide with the interval bound that is
      not ``u``, and 2 of the parabola's x-values would then be equal.
    - **Smallest step:** the paper sets ``delta_0 = eps*(1 + |u|)``; `LZ1` sets ``delta_0 = xtol``, half the width at
      which the solve ends.
    - **No linear interpolation:** the paper interpolates linearly where the parabola's quadratic coefficient is below
      1e-10, because the computed root of the parabola is then unreliable. Whether a coefficient falls below that fixed
      limit depends on the scale of ``f`` and ``x``. `LZ1` computes the root in a form that stays accurate for a nearly
      straight parabola.
    - **Return value:** the paper returns ``u``; `LZ1` returns the interval's midpoint, unless ``f`` is 0 at an
      interval bound.

    The paper leaves these details open, and `LZ1` fills them in as follows:

    - **The tolerance of a good fit:** the paper calls a fit good if ``|f(w) - g(w)|`` is at most ``eps_y`` at the new
      x-value ``w``, and leaves the value of ``eps_y`` to the user. `LZ1` uses ``xtol`` times the slope of the line
      through the interval bounds, so that the error of a good fit shifts the root by at most about ``xtol``.
    - **The first 3 x-values:** `LZ1` starts from the interval bounds and the midpoint.
    - **The previous r at the first iteration:** cushion interpolation needs an ``r`` from before the first iteration.
      `LZ1` uses the midpoint of the initial interval, because the paper's evaluation counts indicate that its program
      does too.
    - **The direction of cushion interpolation where r equals u:** the paper takes the direction from ``sign(r - u)``,
      which is 0 there; `LZ1` steps toward ``z``.
    - **The formula for the parabola's root:** `_root_in_unit_interval` avoids cancellation and overflow.

    `LZ1` tracks a third x-value besides the 2 interval bounds, so it writes its own loop, not `BracketingSolver`'s.

    References:
        - Le, D. (1985). Three new rapidly convergent algorithms for finding a zero of a function. SIAM Journal on
          Scientific and Statistical Computing 6(1), 193-208. `LZ1` follows its description of the algorithm, and the
          test suite compares `LZ1` with its Tables 1 to 6. https://doi.org/10.1137/0906016
    """

    name = "lz1"
    is_bracketing = True
    version = 1

    def _solve(self, state: SolveState) -> float:  # noqa: C901 — helpers would break the step-by-step match with the paper
        """Run the paper's steps 1.1 to 1.5 until `_root_if_converged` returns a root estimate, and return it.

        Each iteration:

        - tests the stopping criterion, and whether the last iteration was a failure;
        - computes the parabola's root ``r``;
        - evaluates ``f`` at the new x-value ``w``;
        - updates the number of good fits in a row;
        - updates the 3 x-values, so that ``x1`` and ``x2`` are the bounds of the smaller interval.

        The variables keep the paper's names, so that the code can be compared with the paper step by step.

        The 3 x-values of the parabola are distinct, because every new x-value ``w`` lies inside the interval, at least
        ``delta_0`` away from its bounds. The x-values stay distinct as long as ``xtol`` exceeds the float
        spacing at the bounds.
        """
        # --- initialization ---------------------
        # Besides the variables of the class docstring, the loop uses these, with the paper's names:
        # - f1, f2, f3 and fw, the values of f at x1, x2, x3 and w;
        # - d, the interval's width, and e, its previous value;
        # - s, the previous value of r;
        # - k, which is 1 after a failure and 0 otherwise;
        # - l, the number of good fits in a row;
        # - w, the new x-value.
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
        r = self._initial_r(x2)
        l = 0  # noqa: E741 — the paper's name

        while True:
            # --- step 1.1: stopping, failure ----
            x_root = self._root_if_converged(x1, f1, x2, f2, xtol_doubled)
            if x_root is not None:
                return x_root
            z = x1 + 0.5 * (x2 - x1)
            s = r
            e, d = d, abs(x1 - x2)
            if abs(f2) < abs(f1):
                u = x2
            else:
                u = x1
            if d <= (2.0 / 3.0) * e:
                k = 0
            else:
                k = 1

            # --- step 1.2: interpolation --------
            # The parabola is g = ga*t^2 + gb*t + gc, where t runs from 0 at x2 to 1 at x1.
            ga, gb, gc = self._parabola_coefficients(x1, f1, x2, f2, x3, f3)
            r = x2 + self._root_in_unit_interval(ga, gb, gc) * (x1 - x2)

            # --- step 1.3: new x-value w --------
            if l == 2 or (l > 2 and k == 0):
                w = r
                smallest_step = self._delta_0(u, state.xtol)
                is_bisection_after_failure = False
            else:
                w = r + math.copysign(0.5 * (r - s), z - u)
                smallest_step = max(d / 10.0, self._delta_0(u, state.xtol))
                is_bisection_after_failure = k == 1
            # If r lies at z or past it, so does w, because w is never closer to u than r is.
            if is_bisection_after_failure or abs(w - u) >= 0.5 * d:
                w = z
            elif abs(w - u) < smallest_step:
                w = u + math.copysign(smallest_step, z - u)
            fw = state.f(w)
            state.x_best = w

            # --- step 1.4: good fits in a row ---
            t = (w - x2) / (x1 - x2)
            gw = (ga * t + gb) * t + gc
            if self._is_good_fit(fw, gw, f1, f2, d, state.xtol):
                l += 1  # noqa: E741
            else:
                l = 0  # noqa: E741

            # --- step 1.5: reduced interval -----
            if (fw > 0.0) != (f1 > 0.0):
                x3, f3 = x2, f2
                x2, f2 = w, fw
            elif d <= abs(x3 - w):
                # x1 is closer to w than x3 is, so x1 replaces x3 as the third x-value.
                x3, f3 = x1, f1
                x1, f1 = x2, f2
                x2, f2 = w, fw
            else:
                x1, f1 = w, fw

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _parabola_coefficients(
        x1: float, f1: float, x2: float, f2: float, x3: float, f3: float
    ) -> tuple[float, float, float]:
        """Return the coefficients ``(a, b, c)`` of the parabola through 3 x-values and their function values.

        The parabola is ``a*t^2 + b*t + c``, where ``t`` runs from 0 at ``x2`` to 1 at ``x1``.
        """
        width = x1 - x2
        f1_minus_f2 = f1 - f2
        a = width * (f1_minus_f2 - width * (f2 - f3) / (x2 - x3)) / (x1 - x3)
        return a, f1_minus_f2 - a, f2

    @staticmethod
    def _root_in_unit_interval(a: float, b: float, c: float) -> float:
        """Return the root between 0 and 1 of the parabola ``a*t^2 + b*t + c``.

        Exactly 1 of the parabola's roots lies there, because its values at 0 and 1 have opposite signs. Where rounding
        leaves no root there, the method returns 0.5, the interval's midpoint, as the paper's step 1.2 does.
        """
        # The coefficients are divided by the largest one, so that the products in the discriminant neither overflow nor
        # all underflow to 0.
        largest_abs_coefficient = max(abs(a), abs(b), abs(c))
        a = a / largest_abs_coefficient
        b = b / largest_abs_coefficient
        c = c / largest_abs_coefficient
        t = 0.5
        discriminant = b * b - 4.0 * a * c
        if discriminant >= 0.0:
            # The sum below adds 2 numbers of the same sign, so it has no cancellation; the textbook formula subtracts
            # them for 1 of its 2 roots. The roots are c/q and q/a, and c/q is the one closer to 0.
            q = -0.5 * (b + math.copysign(math.sqrt(discriminant), b))
            # Each condition tests that the root lies between 0 and 1 before the division, so that the division cannot
            # overflow.
            if abs(c) <= abs(q) and c * q >= 0.0:
                t = c / q
            elif abs(q) <= abs(a) and q * a >= 0.0:
                t = q / a
        return t

    @staticmethod
    def _is_good_fit(fw: float, gw: float, f1: float, f2: float, d: float, xtol: float) -> bool:
        """Return whether the parabola's value ``gw`` is close enough to ``fw``, the value of ``f`` at the new x-value.

        The tolerance is ``xtol`` times the slope of the line through the interval bounds, ``|f1 - f2| / d``, with ``d``
        the interval's width. The division of ``xtol`` by ``d`` comes first, because the slope can overflow.

        The test suite overrides this method with the paper's fixed tolerance ``eps_y``.
        """
        return abs(fw - gw) <= (xtol / d) * abs(f1 - f2)

    @staticmethod
    def _root_if_converged(x1: float, f1: float, x2: float, f2: float, xtol_doubled: float) -> float | None:
        """Return the root estimate if the solve ends at these interval bounds, or ``None`` if it continues.

        The test suite overrides this method with the paper's stopping criterion.
        """
        return interval_root_if_converged(x1, f1, x2, f2, xtol_doubled)

    @staticmethod
    def _initial_r(midpoint: float) -> float:
        """Return ``r`` before the first iteration, from the midpoint of the initial interval.

        The test suite overrides this method, because the paper's program can solve on half of the problem's interval,
        and still takes this ``r`` from the midpoint of the whole interval.
        """
        return midpoint

    @staticmethod
    def _delta_0(u: float, xtol: float) -> float:
        """Return ``delta_0``, the smallest distance between ``u`` and a new x-value.

        The test suite overrides this method to return the paper's value, which depends on ``u``.
        """
        return xtol
