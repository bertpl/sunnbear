"""`LZ4` implements Le's algorithm LZ4, a third-order step with estimated derivatives, safeguarded by bisection."""

from sunnbear._core.solvers.core import Solver, SolveState
from sunnbear._core.solvers.core.stopping import interval_root_if_converged


class LZ4(Solver):
    """`LZ4` implements the algorithm LZ4 of Le (1985), following the numbered steps of the paper's section 2.

    The method keeps 3 x-values:

    - ``x1`` and ``x2``, the interval bounds, where ``f`` has opposite signs;
    - ``x3``, an earlier x-value beyond ``x2``, where ``f`` has the same sign as at ``x2``.

    Each iteration starts from ``u``, the interval bound with the smaller ``|f|``, and estimates the first and second
    derivatives of ``f`` there, ``g(u)`` and ``h``, from the parabola through 3 x-values. It then evaluates the first of
    these x-values that lies between ``u`` and the interval's midpoint ``z``:

    - the third-order step, ``u - f(u)/g(u) - h*f(u)^2 / (2*g(u)^3)``;
    - the Newton step, ``u - f(u)/g(u)``;
    - the midpoint ``z``.

    2 rules send an iteration straight to the midpoint:

    - the interval is wider than 0.595 times its width 3 iterations earlier, which limits a solve to about 4 times
      bisection's evaluations;
    - the parabola has an extremum between ``x1`` and ``x3``.

    After each iteration, the solve ends once the interval is at most ``2*xtol`` wide, or once ``f`` is 0 at an
    interval bound. It returns that bound, or else the interval's midpoint, which then lies within ``xtol`` of a root.

    A step closer than ``delta(u)`` to ``u`` is lengthened to ``delta(u)``. The paper's tolerance function is
    ``delta(x) = eps_1*|x| + eps_2``, with a relative tolerance ``eps_1`` and an absolute tolerance ``eps_2``. `LZ4`
    sets ``eps_1 = 0`` and ``eps_2 = xtol``, so ``delta(u) = xtol``, half the width at which the solve ends.

    `LZ4` deviates from the paper as follows:

    - **Stopping criterion:** the paper also stops once ``|f(u)|`` is at most a tolerance ``eps_y``, which it allows to
      be 0; `LZ4` has no such tolerance.
    - **Return value:** the paper returns ``u``, which then lies within ``2*delta(u)`` of a root.
    - **A Newton step outside the interval:** where ``g(u)`` has the wrong sign, the Newton step points out of the
      interval. The paper's introduction to step 4 bisects then, and so does `LZ4`; the paper's step 4.3 has no test
      for it.
    - **The end of an iteration:** the paper's step 5 continues with step 4.1, which would reuse the previous
      iteration's interval width and derivatives; `LZ4` continues with step 1.
    - **Step 5, not 4.5:** the paper's step 3 refers to a step 4.5, which its corrigendum corrects to step 5.

    `LZ4` tracks a third x-value besides the 2 interval bounds, so it writes its own loop, not `BracketingSolver`'s.

    References:
        - Le, D. (1985). An efficient derivative-free method for solving nonlinear equations. ACM Transactions on
          Mathematical Software 11(3), 250-262. `LZ4` follows its description of the algorithm, and the test suite
          compares `LZ4` with its Tables I to VII. https://doi.org/10.1145/214408.214416
        - Le, D. (1989). Corrigenda: "An efficient derivative-free method for solving nonlinear equations". ACM
          Transactions on Mathematical Software 15(3), 287. It corrects the reference to a step 4.5.
          https://doi.org/10.1145/66888.356283
    """

    name = "lz4"
    is_bracketing = True
    version = 1

    def _solve(self, state: SolveState) -> float:  # noqa: C901 — helpers would break the step-by-step match with the paper
        """Run the steps of the paper's section 2 and return the root estimate of `_root_if_converged`.

        The variables keep the paper's names, so that the code can be compared with the paper step by step. Besides
        the variables of the class docstring, the code uses these:

        - ``f1``, ``f2``, ``f3``, ``fu``, ``fc`` and ``fw``, the values of ``f`` at ``x1``, ``x2``, ``x3``, ``u``,
          ``c`` and ``w``;
        - ``d``, the interval's width, and ``d1``, ``d2`` and ``d3``, its widths 1, 2 and 3 iterations earlier;
        - ``c``, the third x-value of the parabola through ``x2``, ``x3`` and ``c``;
        - ``is_interpolation``, the paper's ``int``: whether ``c`` is ``x1``, so that the root lies between the
          parabola's x-values, or the ``x3`` of the previous iteration, so that the root lies beyond them;
        - ``ge``, the parabola's slope at ``e``, the middle of ``x2`` and ``c``;
        - ``w``, the new x-value.

        The 3 x-values of the parabola differ, because every ``w`` lies inside the interval, at least ``delta(u)``
        away from its bounds.
        """
        # --- initialization -------------------------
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
        d = 2.0 * abs(a - b)
        d1 = 2.0 * d
        d2 = 2.0 * d1

        while True:
            # --- step 1: widths and best bound ------
            z = x1 + 0.5 * (x2 - x1)
            d3, d2, d1, d = d2, d1, d, abs(x1 - x2)
            if abs(f1) < abs(f2):
                u, fu = x1, f1
            else:
                u, fu = x2, f2

            # --- step 2: stopping criterion ---------
            x_root = self._root_if_converged(x1, f1, x2, f2, xtol_doubled)
            if x_root is not None:
                return x_root

            # --- step 3: estimated derivatives ------
            if is_interpolation:
                c, fc = x1, f1
            e = x2 + 0.5 * (c - x2)
            ge = (f2 - fc) / (x2 - c)
            h = 2.0 * ((f2 - f3) / (x2 - x3) - ge) / (x3 - c)

            # --- step 4: new x-value w --------------
            w = z
            # An interpolating parabola with slopes of opposite signs at x1 and x3 has an extremum between them.
            has_extremum = is_interpolation and (ge + h * (x1 - e)) * (ge + h * (x3 - e)) <= 0.0
            if d <= 0.595 * d3 and not has_extremum:
                gu = ge + h * (u - e)
                gu_cubed = gu * gu * gu
                delta = self._delta(u, state.xtol)
                is_step_usable = False
                # Both conditions on the step's length are the paper's, multiplied out so that no division overflows
                # or divides by 0.
                if abs(2.0 * fu * (gu * gu) + h * (fu * fu)) < abs(d * gu_cubed):
                    w = u - fu / gu - h * (fu * fu) / (2.0 * gu_cubed)
                    is_step_usable = self._is_between(w, z, u)
                if not is_step_usable and abs(fu) < abs(0.5 * d * gu):
                    w = u - fu / gu
                    is_step_usable = self._is_between(w, z, u)
                if not is_step_usable:
                    w = z
                elif abs(w - u) < delta:
                    if z > u:
                        w = u + delta
                    else:
                        w = u - delta
            fw = state.f(w)
            state.x_best = w

            # --- step 5: reduced interval -----------
            is_w_on_side_of_x1 = (fw > 0.0) == (f1 > 0.0)
            is_x3_far_from_w = d <= abs(x3 - w)
            is_interpolation = is_w_on_side_of_x1 or is_x3_far_from_w
            if is_w_on_side_of_x1 and is_x3_far_from_w:
                # x1 is closer to w than x3 is, so x1 replaces x3, and x1 and x2 swap sides.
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

        The test suite overrides this method to apply the paper's own stopping criterion where it reproduces the
        paper's published counts.
        """
        return interval_root_if_converged(x1, f1, x2, f2, xtol_doubled)

    @staticmethod
    def _delta(u: float, xtol: float) -> float:
        """Return the paper's ``delta(u)``, the smallest distance between ``u`` and a new x-value.

        The test suite overrides this method to apply the paper's tolerance functions, which depend on ``u``.
        """
        return xtol

    @staticmethod
    def _is_between(w: float, z: float, u: float) -> bool:
        """Return whether ``w`` lies between ``z`` and ``u``, bounds included, whichever of the 2 is larger."""
        return z <= w <= u or u <= w <= z
