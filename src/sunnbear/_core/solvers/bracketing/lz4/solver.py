"""`LZ4` implements Le's algorithm LZ4, a third-order step with estimated derivatives, safeguarded by bisection."""

from sunnbear._core.solvers.core import Solver, SolveState
from sunnbear._core.solvers.core.stopping import interval_root_if_converged


class LZ4(Solver):
    """`LZ4` implements the algorithm LZ4 of Le (1985), following the numbered steps of the paper's section 2.

    The method keeps 3 x-values:

    - ``x1`` and ``x2``, the interval bounds, where ``f`` has opposite signs;
    - ``x3``, an earlier x-value where ``f`` has the same sign as at ``x2``; it lies beyond ``x2``, unless a step left
      the interval.

    Each iteration starts from ``u``, the interval bound with the smaller ``|f|``, and estimates the first and second
    derivatives of ``f`` there, ``g(u)`` and ``h``, from the parabola through ``x2``, ``x3`` and a third x-value ``c``,
    which is ``x1`` or the previous iteration's ``x3``.

    The iteration then evaluates the first x-value of this list whose condition holds:

    - the third-order step, ``u - f(u)/g(u) - h*f(u)^2 / (2*g(u)^3)``, if it is shorter than half the interval and lands
      between ``u`` and the interval's midpoint ``z``;
    - the Newton step, ``u - f(u)/g(u)``, if it is shorter than half the interval;
    - the midpoint ``z``.

    Where ``g(u)`` and the slope of the line through the interval bounds have opposite signs, the Newton step points out
    of the interval. `LZ4` takes that step, as the paper's step 4.3 does, so it can evaluate ``f`` outside the interval.
    Such a solve can fail in 2 ways:

    - ``f`` can raise an error outside the interval;
    - the step can land on ``x3``, after which the next iteration divides by 0.

    The paper's introduction to step 4 says to bisect for such a step, but step 4.3 does not test the step's direction.
    `LZ4` follows step 4.3, because more of the paper's published evaluation counts reproduce that way.

    An iteration goes straight to the midpoint where either of 2 conditions holds:

    - the interval is wider than 0.595 times its width 3 iterations earlier, which limits a solve to about 4 times
      bisection's evaluations, unless a Newton step leaves the interval;
    - the parabola has an extremum between ``x1`` and ``x3``.

    After each iteration, the solve ends once the interval is at most ``2*xtol`` wide, or once ``f`` is 0 at an
    interval bound. The solve returns that bound, or else the interval's midpoint, which then lies within
    ``xtol`` of a root.

    The paper's tolerance function is ``delta(x) = eps_1*|x| + eps_2``, with a relative tolerance ``eps_1`` and an
    absolute tolerance ``eps_2``. A step closer than ``delta(u)`` to ``u`` is lengthened to ``delta(u)``. `LZ4` sets
    ``eps_1 = 0`` and ``eps_2 = xtol``, so ``delta(u) = xtol``, half the width at which the solve ends.

    `LZ4` deviates from the paper as follows:

    - **Stopping criterion:** the paper also stops once ``|f(u)|`` is at most a tolerance ``eps_y``, which it allows to
      be 0; `LZ4` has no such tolerance.
    - **Return value:** the paper returns ``u``, which then lies within ``2*delta(u)`` of a root; `LZ4`
      returns the interval's midpoint, unless ``f`` is 0 at an interval bound.
    - **The end of an iteration:** the paper's step 5 continues with step 4.1, which would reuse the previous
      iteration's interval width and derivatives; `LZ4` continues with step 1.
    - **Step 5, not 4.5:** the paper's step 3 refers to a step 4.5, which its corrigendum corrects to step 5;
      `LZ4` follows the corrigendum.
    - **Sign test:** the paper's step 4.1 detects an extremum of the parabola between ``x1`` and ``x3`` with the test
      ``g(x1) * g(x3) <= 0``, on the slopes at ``x1`` and ``x3``. `LZ4` compares the signs of the 2 slopes directly.

      The product of 2 small slopes of the same sign can underflow to 0. The paper's test then reports an extremum that
      does not exist, and the iteration goes to the midpoint.

    `LZ4` tracks a third x-value besides the 2 interval bounds, so it writes its own loop, not `BracketingSolver`'s.

    References:
        - Le, D. (1985). An efficient derivative-free method for solving nonlinear equations. ACM Transactions on
          Mathematical Software 11(3), 250-262. `LZ4` follows its description of the algorithm, and the test suite
          compares `LZ4` with its Tables I to VII. https://doi.org/10.1145/214408.214416
        - Le, D. (1989). Corrigenda: "An efficient derivative-free method for solving nonlinear equations". ACM
          Transactions on Mathematical Software 15(3), 287. The corrigendum corrects the reference to a step 4.5.
          https://doi.org/10.1145/66888.356283
    """

    name = "lz4"
    is_bracketing = True
    version = 3

    def _solve(self, state: SolveState) -> float:  # noqa: C901 — helpers would break the step-by-step match with the paper
        """Run the steps of the paper's section 2 until `_root_if_converged` returns a root estimate, and return it.

        Each iteration:

        - updates the interval's last 4 widths, and chooses ``u``;
        - tests the stopping criterion;
        - estimates the derivatives ``g(u)`` and ``h``;
        - evaluates ``f`` at the new x-value ``w``;
        - updates the 3 x-values, so that ``x1`` and ``x2`` are the bounds of the new interval.

        The variables keep the paper's names, so that the code can be compared with the paper step by step.

        The 3 x-values of the parabola are distinct, so the divisions of step 3 never divide by 0, as long as 2
        conditions hold:

        - every new x-value ``w`` lies inside the interval, where it is at least ``delta(u)`` away from both bounds; a
          Newton step out of the interval violates this condition;
        - ``xtol`` exceeds the float spacing at the bounds.
        """
        # --- initialization ---------------------
        # Besides the variables of the class docstring, the loop uses these, with the paper's names:
        # - f1, f2, f3, fu, fc and fw, the values of f at x1, x2, x3, u, c and w;
        # - d, the interval's width, and d1, d2 and d3, its widths 1, 2 and 3 iterations earlier;
        # - c, the x-value that, with x2 and x3, defines the parabola;
        # - is_interpolation, the paper's variable `int`: true where c is x1, so the root lies between the parabola's
        #   x-values, and false where c is the previous iteration's x3, so the root lies beyond them;
        # - ge, the parabola's slope at e, the middle of x2 and c;
        # - w, the new x-value.
        interval = state.interval
        a, fa, b, fb = interval.a, interval.fa, interval.b, interval.fb
        xtol_doubled = 2.0 * state.xtol
        x1, f1 = a, fa
        x2 = 0.5 * (a + b)
        f2 = state.f(x2)
        state.x_best = x2
        if (f1 > 0.0) == (f2 > 0.0):
            x3, f3 = x1, f1
            x1, f1 = b, fb
        else:
            x3, f3 = b, fb
        is_interpolation = True
        # The widths before the first iteration start large, so that the test `d <= 0.595 * d3` cannot send any of the
        # first 3 iterations to the midpoint.
        d = 2.0 * abs(a - b)
        d1 = 2.0 * d
        d2 = 2.0 * d1

        while True:
            # --- step 1: widths and bound u -----
            z = x1 + 0.5 * (x2 - x1)
            d3, d2, d1, d = d2, d1, d, abs(x1 - x2)
            if abs(f1) < abs(f2):
                u, fu = x1, f1
            else:
                u, fu = x2, f2

            # --- step 2: stopping criterion -----
            x_root = self._root_if_converged(x1, f1, x2, f2, xtol_doubled)
            if x_root is not None:
                return x_root

            # --- step 3: estimated derivatives --
            if is_interpolation:
                c, fc = x1, f1
            e = x2 + 0.5 * (c - x2)
            ge = (f2 - fc) / (x2 - c)
            h = 2.0 * ((f2 - f3) / (x2 - x3) - ge) / (x3 - c)

            # --- step 4: new x-value w ----------
            w = z
            # An interpolating parabola with slopes of opposite signs at x1 and x3 has an extremum between them.
            if is_interpolation:
                # The signs are compared directly, where the paper multiplies the slopes, because the product of 2
                # small slopes can underflow to 0. A slope of 0 counts as an extremum, as in the paper's test.
                slope_at_x1 = ge + h * (x1 - e)
                slope_at_x3 = ge + h * (x3 - e)
                are_both_slopes_positive = slope_at_x1 > 0.0 and slope_at_x3 > 0.0
                are_both_slopes_negative = slope_at_x1 < 0.0 and slope_at_x3 < 0.0
                has_extremum = not (are_both_slopes_positive or are_both_slopes_negative)
            else:
                has_extremum = False
            if d <= 0.595 * d3 and not has_extremum:
                gu = ge + h * (u - e)
                gu_cubed = gu * gu * gu
                delta = self._delta(u, state.xtol)
                is_step_chosen = False
                # The paper states both conditions on the step's length without a division, so that no division
                # overflows or divides by 0.
                if abs(2.0 * fu * (gu * gu) + h * (fu * fu)) < abs(d * gu_cubed):
                    w = u - fu / gu - h * (fu * fu) / (2.0 * gu_cubed)
                    is_step_chosen = z <= w <= u or u <= w <= z
                if not is_step_chosen and abs(fu) < abs(0.5 * d * gu):
                    # As in the paper's step 4.3, the Newton step has no test on where it lands.
                    w = u - fu / gu
                    is_step_chosen = True
                if not is_step_chosen:
                    w = z
                elif abs(w - u) < delta:
                    if z > u:
                        w = u + delta
                    else:
                        w = u - delta
            fw = state.f(w)
            state.x_best = w

            # --- step 5: reduced interval -------
            is_w_on_side_of_x1 = (fw > 0.0) == (f1 > 0.0)
            is_x3_far_from_w = d <= abs(x3 - w)
            is_interpolation = is_w_on_side_of_x1 or is_x3_far_from_w
            if is_w_on_side_of_x1 and is_x3_far_from_w:
                # x1 is closer to w than x3 is, so x1 replaces x3 as the third x-value.
                x3, f3 = x1, f1
                x1, f1 = x2, f2
                x2, f2 = w, fw
            elif is_w_on_side_of_x1:
                x1, f1 = w, fw
            else:
                if not is_x3_far_from_w:
                    c, fc = x3, f3
                x3, f3 = x2, f2
                x2, f2 = w, fw

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _root_if_converged(x1: float, f1: float, x2: float, f2: float, xtol_doubled: float) -> float | None:
        """Return the root estimate if the solve ends at these interval bounds, or ``None`` if it continues.

        The test suite overrides this method with the paper's own stopping criterion, to reproduce the paper's
        published counts.
        """
        return interval_root_if_converged(x1, f1, x2, f2, xtol_doubled)

    @staticmethod
    def _delta(u: float, xtol: float) -> float:
        """Return the paper's ``delta(u)``, the smallest distance between ``u`` and a new x-value.

        The test suite overrides this method to apply the paper's tolerance functions, which depend on ``u``.
        """
        return xtol
