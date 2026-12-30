"""`LZ1` implements Le's algorithm LZ1, which steps past the root of an interpolating parabola, or bisects."""

import math

from sunnbear._core.solvers.core import Solver, SolveState
from sunnbear._core.solvers.core.stopping import interval_root_if_converged


class LZ1(Solver):
    """`LZ1` implements the algorithm LZ1 of Le (1985), following the numbered steps of the paper's section 2.

    The method keeps 3 x-values:

    - ``x1`` and ``x2``, the interval bounds, where ``f`` has opposite signs;
    - ``x3``, an earlier x-value beyond ``x2``, where ``f`` has the same sign as at ``x2``.

    Each iteration uses a curve ``g``, the parabola through the 3 x-values. If the parabola's quadratic coefficient
    ``a`` is below 1e-10 in magnitude, ``g`` is the line through the interval bounds instead.

    The paper uses the line because the computed root of a nearly straight parabola is unreliable. The limit of 1e-10
    does not scale with ``f`` or ``x``, so multiplying ``f`` by a constant can change the steps. If that constant is
    small enough, every ``g`` is a line.

    Each iteration determines:

    - ``r``, the root of ``g`` that lies in the interval;
    - whether the previous iteration was a failure, which is an iteration that leaves the interval wider than 2/3 of
      its previous width;
    - the number of good fits in a row in the previous iterations, where an iteration has a good fit if its ``g``
      predicts ``f`` at its new x-value to within a tolerance.

    With ``u`` the interval bound with the smaller ``|f|``, and ``z`` the interval's midpoint, each iteration then
    evaluates:

    - **by default,** an x-value that lies farther from ``u`` than ``r`` does, by half the distance between ``r`` and
      the ``r`` of the previous iteration, which the paper calls cushion interpolation;
    - **after exactly 2 good fits in a row,** whether or not the previous iteration was a failure, ``r`` itself, which
      the paper calls direct interpolation;
    - **after 3 or more good fits,** also ``r``, but ``z`` after a failure;
    - **after a failure with fewer than 2 good fits,** or where the x-value of cushion interpolation lies at ``z`` or
      past it, the midpoint ``z``.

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

    - **Stopping criterion:** the paper advises against stopping on the interval's width, particularly for LZ1. `LZ1`
      stops only on the width, or where ``f`` is 0 at an interval bound, because only these guarantee a result within
      ``xtol`` of a root.
    - **After the third good fit in a row,** the paper's solve ends. `LZ1` continues with direct interpolation as long
      as the fits stay good, and bisects after a failure.
    - **Small function values:** the paper also stops once ``|f(u)|`` is at most ``min(eps_y, eps)``, with ``eps_y`` a
      tolerance on function values and ``eps`` a machine-dependent tolerance. `LZ1` has no such tolerance.
    - **Direct interpolation at an interval bound:** the paper evaluates ``r`` wherever it lies in the interval. `LZ1`
      evaluates ``z`` where ``r`` equals the interval bound that is not ``u``. Evaluating that bound again would give
      the next parabola 2 equal x-values, and computing that parabola's coefficients would divide by 0.
    - **Smallest step:** the paper sets ``delta_0 = eps*(1 + |u|)``; `LZ1` sets ``delta_0 = xtol``, half the width at
      which the solve ends.
    - **Limit for linear interpolation:** the paper prints the limit as ``a < 1e-10``, without the absolute value, which
      would replace every parabola with a negative ``a`` by a line. `LZ1` compares ``|a|`` with the limit, because more
      of the paper's published evaluation counts reproduce that way.
    - **Return value:** the paper returns ``u``; `LZ1` returns the interval's midpoint, unless ``f`` is 0 at an
      interval bound.

    The paper leaves these details open, and `LZ1` fills them in as follows:

    - **The tolerance of a good fit:** the paper calls a fit good if ``|f(w) - g(w)| <= eps_y`` at the new x-value
      ``w``, and leaves ``eps_y`` to the user. `LZ1` uses ``xtol`` times the slope of the line through the interval
      bounds, so that the error of a good fit shifts the root by at most about ``xtol``.
    - **The first 3 x-values:** `LZ1` starts from the interval bounds and the midpoint.
    - **The previous r at the first iteration:** cushion interpolation needs an ``r`` from before the first iteration.
      `LZ1` uses the midpoint of the initial interval, because the paper's evaluation counts indicate that its program
      does too.
    - **The direction of cushion interpolation where r equals u:** the paper takes the direction from ``sign(r - u)``,
      which is 0 there; `LZ1` steps toward ``z``.
    - **The line of linear interpolation:** the paper doesn't say through which x-values the line runs; `LZ1` takes
      the interval bounds, so that the line's root lies in the interval.
    - **The formula for the parabola's root:** `_parabola_root` avoids cancellation and overflow.

    `LZ1` tracks a third x-value besides the 2 interval bounds, so it writes its own loop, not `BracketingSolver`'s.

    References:
        - Le, D. (1985). Three new rapidly convergent algorithms for finding a zero of a function. SIAM Journal on
          Scientific and Statistical Computing 6(1), 193-208. `LZ1` follows the paper's description of the algorithm,
          and the test suite compares `LZ1` with the paper's Tables 1 to 6. https://doi.org/10.1137/0906016
    """

    name = "lz1"
    is_bracketing = True
    version = 2

    def _solve(self, state: SolveState) -> float:  # noqa: C901 — helpers would break the step-by-step match with the paper
        """Run the paper's steps 1.1 to 1.5 until `_root_if_converged` returns a root estimate, and return it.

        Each iteration:

        - tests the stopping criterion, and whether the last iteration was a failure;
        - computes ``r``, the root of the parabola or line ``g``;
        - evaluates ``f`` at the new x-value ``w``;
        - updates the number of good fits in a row;
        - updates the 3 x-values, so that ``x1`` and ``x2`` are the bounds of the smaller interval.

        The variables keep the paper's names, so that the code can be compared with the paper step by step.

        The 3 x-values of the parabola are distinct as long as ``xtol`` exceeds the float spacing at the interval
        bounds, because every new x-value ``w`` lies at least ``delta_0`` away from ``u``, and is never equal to the
        interval bound that is not ``u``.
        """
        # --- initialization ---------------------
        # Besides the variables of the class docstring, the loop uses these, with the paper's names:
        # - f1, f2, f3 and fw, the values of f at x1, x2, x3 and w;
        # - d, the interval's width, and e, its previous value;
        # - s, the previous value of r;
        # - k, which is 1 after a failure and 0 otherwise;
        # - l, the number of good fits in a row;
        # - w, the new x-value.
        # The paper has no name for far_bound, the interval bound that is not u.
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
                u, far_bound = x2, x1
            else:
                u, far_bound = x1, x2
            if d <= (2.0 / 3.0) * e:
                k = 0
            else:
                k = 1

            # --- step 1.2: interpolation --------
            # The parabola or line is g = ga*t^2 + gb*t + gc, where t runs from 0 at x2 to 1 at x1.
            ga, gb, gc = self._parabola_coefficients(x1, f1, x2, f2, x3, f3)
            r = self._parabola_root(x1, x2, ga, gb, gc)

            # --- step 1.3: new x-value w --------
            if l == 2 or (l > 2 and k == 0):
                # Direct interpolation evaluates the parabola's root itself.
                w = r
                smallest_step = self._delta_0(u, state.xtol)
                # Evaluating the far bound again would make 2 x-values equal, and computing the next parabola's
                # coefficients divides by their difference.
                is_bisection = r == far_bound
            else:
                # Cushion interpolation steps past the parabola's root, by half the change in r.
                w = r + math.copysign(0.5 * (r - s), z - u)
                smallest_step = max(d / 10.0, self._delta_0(u, state.xtol))
                # If r lies at z or past it, so does w, because w is never closer to u than r is.
                is_bisection = k == 1 or abs(w - u) >= 0.5 * d
            if is_bisection:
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

        The parabola is ``a*t^2 + b*t + c``, where ``t`` runs from 0 at ``x2`` to 1 at ``x1``. Where the quadratic
        coefficient in terms of x is below 1e-10 in magnitude, the method returns the line through ``x1`` and ``x2``,
        with ``a = 0``. The paper's step 1.2 does the same, but prints the limit without the absolute value.
        """
        width = x1 - x2
        f1_minus_f2 = f1 - f2
        a = width * (f1_minus_f2 - width * (f2 - f3) / (x2 - x3)) / (x1 - x3)
        # The quadratic coefficient in terms of x is the one in terms of t, divided by the squared width.
        if abs(a) < 1e-10 * (width * width):
            return 0.0, f1_minus_f2, f2
        else:
            return a, f1_minus_f2 - a, f2

    @staticmethod
    def _parabola_root(x1: float, x2: float, a: float, b: float, c: float) -> float:
        """Return the root between ``x1`` and ``x2`` of the parabola with the given `_parabola_coefficients`.

        Exactly 1 of the parabola's roots lies there, because its values at ``x1`` and ``x2`` have opposite signs. Where
        rounding leaves no root there, the method returns the midpoint of ``x1`` and ``x2``, as the paper's step 1.2
        does.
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
        return x2 + t * (x1 - x2)

    @staticmethod
    def _is_good_fit(fw: float, gw: float, f1: float, f2: float, d: float, xtol: float) -> bool:
        """Return whether the parabola's value ``gw`` is close enough to ``fw``, the value of ``f`` at the new x-value.

        The tolerance is ``xtol`` times the slope of the line through the interval bounds, ``|f1 - f2| / d``, with ``d``
        the interval's width.

        The test suite overrides this method with the paper's fixed tolerance ``eps_y``.
        """
        # The division of xtol by d comes first, because the slope |f1 - f2| / d can overflow.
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
