"""`LZ2` implements Le's algorithm LZ2: quadratic interpolation, with bisection where the interval shrinks slowly."""

import math

from sunnbear._core.solvers.core import Solver, SolveState
from sunnbear._core.solvers.core.stopping import interval_root_if_converged


class LZ2(Solver):
    """`LZ2` implements the algorithm LZ2 of Le (1985), following the numbered steps of the paper's section 3.

    The method keeps 3 x-values:

    - ``x1`` and ``x2``, the interval bounds, where ``f`` has opposite signs;
    - ``x3``, an earlier x-value beyond ``x2``, where ``f`` has the same sign as at ``x2``.

    Each iteration takes the parabola through the 3 x-values, and computes ``r``, the parabola's root in the interval.
    If the parabola's quadratic coefficient ``a`` is below 1e-10 in magnitude, ``r`` is the root of the line through the
    interval bounds.

    The paper uses the line because the computed root of a nearly straight parabola is unreliable. The limit of 1e-10
    does not scale with ``f`` or ``x``, so multiplying ``f`` by a constant can change the steps. If that constant is
    small enough, every ``r`` is the root of a line.

    Each iteration also counts the failures in a row, where a failure is an iteration that leaves the interval wider
    than 0.6 times its previous width.

    With ``u`` the interval bound with the smaller ``|f|``, and ``z`` the interval's midpoint, each iteration then
    evaluates:

    - **after no failure,** ``r`` itself, which the paper calls direct interpolation;
    - **after 1 failure,** an x-value that lies farther from ``u`` than ``r`` does, by half the distance between ``r``
      and the ``r`` of the previous iteration, which the paper calls cushion interpolation;
    - **after 2 failures,** or where the x-value of either case above lies at ``z`` or past it, the midpoint ``z``.

    The longer step after 1 failure makes it more likely that the root of ``f`` lies between ``u`` and the new x-value.
    Where it does, the next interval is less than half as wide as the current one.

    The bisection after 2 failures limits a solve to about 3 times bisection's evaluations.

    After each iteration, the solve ends once the interval is at most ``2*xtol`` wide, or once ``f`` is 0 at an
    interval bound. The solve returns that bound, or else the interval's midpoint, which then lies within ``xtol`` of a
    root.

    Each new x-value lies at least a distance ``delta_0`` from ``u``. The paper sets ``delta_0 = eps*(1 + |u|)``, with a
    tolerance ``eps``; `LZ2` sets ``delta_0 = xtol``, half the width at which the solve ends. After 1 failure, the
    distance is also at least 1/100 of the interval's width.

    `LZ2` deviates from the paper as follows:

    - **Stopping criterion:** the paper also stops once ``|f(u)|`` is at most a tolerance ``eps_y``; `LZ2` has no such
      tolerance.
    - **Return value:** the paper returns ``u``, which then lies within ``2*delta_0`` of a root; `LZ2` returns the
      interval's midpoint, unless ``f`` is 0 at an interval bound.
    - **Limit for linear interpolation:** the paper prints the limit as ``a < 1e-10``, without the absolute value, which
      would replace every parabola with a negative ``a`` by a line. `LZ2` compares ``|a|`` with the limit, because more
      of the paper's published evaluation counts reproduce that way.

    The paper leaves these details open:

    - **The first 3 x-values:** `LZ2` starts from the interval bounds and the midpoint.
    - **The direction of cushion interpolation where r equals u:** the paper takes the direction from ``sign(r - u)``,
      which is 0 there; `LZ2` steps toward ``z``.
    - **The line of linear interpolation:** the paper doesn't say through which x-values the line runs; `LZ2` takes
      the interval bounds, so that the line's root lies in the interval.
    - **The formula for the parabola's root:** `_parabola_root` avoids cancellation and overflow.

    `LZ2` tracks a third x-value besides the 2 interval bounds, so it writes its own loop, not `BracketingSolver`'s.

    References:
        - Le, D. (1985). Three new rapidly convergent algorithms for finding a zero of a function. SIAM Journal on
          Scientific and Statistical Computing 6(1), 193-208. `LZ2` follows its description of the algorithm, and the
          test suite compares `LZ2` with its Tables 1 to 6. https://doi.org/10.1137/0906016
    """

    name = "lz2"
    is_bracketing = True
    version = 2

    def _solve(self, state: SolveState) -> float:  # noqa: C901 — helpers would break the step-by-step match with the paper
        """Run the paper's steps 2.1 to 2.4 until `_root_if_converged` returns a root estimate, and return it.

        Each iteration tests the stopping criterion, updates the number of failures in a row, computes the parabola's
        root ``r``, evaluates ``f`` at the new x-value ``w``, and updates the 3 x-values, so that ``x1`` and ``x2`` are
        the bounds of the smaller interval.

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
        # - k, the number of failures in a row;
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
        # The midpoint halved the interval, so the first iteration follows no failure and does not use s.
        d = abs(a - b)
        r = x2
        k = 0

        while True:
            # --- step 2.1: stopping, failures ---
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
            if d <= 0.6 * e:
                k = 0
            else:
                k += 1

            # --- step 2.2: interpolation --------
            r = self._parabola_root(x1, f1, x2, f2, x3, f3)

            # --- step 2.3: new x-value w --------
            if k == 0:
                w = r
                smallest_step = self._delta_0(u, state.xtol)
            else:
                w = r + math.copysign(0.5 * (r - s), z - u)
                smallest_step = max(d / 100.0, self._delta_0(u, state.xtol))
            # k never exceeds 2, because the bisection at k = 2 halves the interval, which resets k to 0.
            # If r lies at z or past it, so does w, because w is never closer to u than r is.
            if k == 2 or abs(w - u) >= 0.5 * d:
                w = z
            elif abs(w - u) < smallest_step:
                w = u + math.copysign(smallest_step, z - u)
            fw = state.f(w)
            state.x_best = w

            # --- step 2.4: reduced interval -----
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
    def _parabola_root(x1: float, f1: float, x2: float, f2: float, x3: float, f3: float) -> float:
        """Return the root between ``x1`` and ``x2`` of the parabola through 3 x-values and their function values.

        Where the parabola's quadratic coefficient in terms of x is below 1e-10 in magnitude, the method returns the
        root of the line through ``x1`` and ``x2``. The paper's step 1.2, which LZ2 shares with LZ1, does the same, but
        prints the limit without the absolute value.

        Exactly 1 of the parabola's roots lies between ``x1`` and ``x2``, because ``f1`` and ``f2`` have opposite signs.
        Where rounding leaves no root between them, the method returns their midpoint, as the paper's step 1.2 does.
        """
        # The function values are divided by the largest |f|, so that the products in the discriminant neither overflow
        # nor all underflow to 0.
        largest_abs_f = max(abs(f1), abs(f2), abs(f3))
        f1 = f1 / largest_abs_f
        f2 = f2 / largest_abs_f
        f3 = f3 / largest_abs_f
        # The parabola is a*t^2 + b*t + c, where t runs from 0 at x2 to 1 at x1.
        width = x1 - x2
        f1_minus_f2 = f1 - f2
        a = width * (f1_minus_f2 - width * (f2 - f3) / (x2 - x3)) / (x1 - x3)
        # The limit of 1e-10 applies to the quadratic coefficient in terms of x. For the function values before their
        # division by largest_abs_f, that coefficient is a*largest_abs_f/width^2.
        if abs(a) * largest_abs_f < 1e-10 * (width * width):
            a = 0.0
        b = f1_minus_f2 - a
        c = f2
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
        return x2 + t * width

    @staticmethod
    def _root_if_converged(x1: float, f1: float, x2: float, f2: float, xtol_doubled: float) -> float | None:
        """Return the root estimate if the solve ends at these interval bounds, or ``None`` if it continues.

        The test suite overrides this method with the stopping criterion of the paper's published counts.
        """
        return interval_root_if_converged(x1, f1, x2, f2, xtol_doubled)

    @staticmethod
    def _delta_0(u: float, xtol: float) -> float:
        """Return ``delta_0``, the smallest distance between ``u`` and a new x-value.

        The test suite overrides this method to return the paper's value, which depends on ``u``.
        """
        return xtol
