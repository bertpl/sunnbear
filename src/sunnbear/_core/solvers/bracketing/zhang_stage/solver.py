"""`ZhangStage` implements Zhang's method as corrected by Stage, a simpler alternative to Brent's method."""

from sunnbear._core.solvers.core import Solver, SolveState
from sunnbear._core.solvers.core.stopping import interval_root_if_converged

from .variant import ZhangStageVariant


class ZhangStage(Solver):
    """`ZhangStage` implements the method of Zhang (2011) as corrected by Stage (2013), in 3 variants.

    Each iteration works on the interval ``[a, b]``:

    - it evaluates the midpoint ``c``;
    - it evaluates an interpolated x-value ``s``:

      - by inverse quadratic interpolation: a quadratic that gives x as a function of ``f`` is fitted at ``a``, ``b``
        and ``c``, and ``s`` is its value at ``f = 0``;
      - by the secant rule where ``f(c)`` equals ``f(a)`` or ``f(b)``, because that quadratic then does not exist. The
        secant rule uses the half of the interval, ``[a, c]`` or ``[c, b]``, that holds the root;
    - ``c`` and ``s`` split the interval into 3 parts, and the iteration keeps a part that holds a root.

    ``variant``, a value of `ZhangStageVariant`, picks 1 of Stage's 3 options for an ``s`` outside the interval:

        "midpoint_only":  no second evaluation, so the iteration is a bisection; Stage calls this option "Zhang"
        "bisection":      s becomes the midpoint of the half that holds the root; Stage calls this option "Zhang Mid"
        "secant":         the secant rule on the half that holds the root gives s; Stage calls this option "Zhang Sec"

    Each iteration takes at most 2 evaluations and at least halves the interval, so a solve takes at most about twice
    bisection's evaluations.

    Before each iteration, the solve ends once the interval is at most ``2*xtol`` wide, or once ``f`` is 0 at an
    interval bound. The solve returns that bound, or else the interval's midpoint, which then lies within ``xtol`` of a
    root.

    Stage corrects Zhang's description of the method in these places:

    - **The part that is kept:** Zhang assumes ``a < b``, but his rules select the correct part only for ``b < a``.
    - **An s outside the interval:** Zhang does not handle it, and his rules can then lose the root.
    - **The secant rule:** Zhang does not state which 2 x-values it uses.
    - **A zero at c or s:** Zhang's rules do not always keep it as an interval bound.

    `ZhangStage` deviates from Stage's paper as follows:

    - **Stopping criterion:** the paper's experiments also stop once ``|f|`` at an interval bound is at most 1e-15.
      `ZhangStage` stops only on the width, or where ``f`` is 0 at an interval bound, because only these guarantee a
      result within ``xtol`` of a root.
    - **Return value:** the paper returns ``a`` or ``b``; `ZhangStage` returns the interval's midpoint, unless ``f`` is
      0 at an interval bound.
    - **Sign tests:** the paper tests the sign of a product, such as ``f(a)*f(c) < 0``. The product of 2 small values
      can underflow to 0, and the solve can then lose the root, so `ZhangStage` compares the signs directly.

    The paper leaves these details open, and `ZhangStage` fills them in as follows:

    - **The option for an s outside the interval:** the paper's tests do not settle which of its 3 options is
      best, although it favors the secant rule, so each option is a variant.
    - **The formula for inverse quadratic interpolation:** ``s`` is a weighted sum of ``a``, ``b`` and ``c``, and
      `ZhangStage` computes each weight as a product of 2 quotients. The usual form divides products of function
      values, which can underflow to 0 where ``f`` is close to 0.
    - **The formula for the secant rule:** `ZhangStage` starts at the interval bound of the half that holds the root,
      ``a`` or ``b``, and steps toward ``c`` by a fraction of the distance between that bound and ``c``. Rounding and
      overflow then cannot place ``s`` outside the interval.

    An iteration can evaluate 2 x-values before it updates the interval, so `ZhangStage` writes its own loop, not
    `BracketingSolver`'s.

    References:
        - Stage, S. A. (2013). Comments on an improvement to the Brent's method. International Journal of Experimental
          Algorithms 4(1), 1-16. `ZhangStage` follows the corrected algorithm of its section 2.2, with the 3 options of
          its section 2.1; the test suite checks what its sections 3.6, 3.7 and 3.11 state about the method.
          https://www.cscjournals.org/manuscript/Journals/IJEA/Volume4/Issue1/IJEA-33.pdf
        - Zhang, Z. (2011). An improvement to the Brent's method. International Journal of Experimental Algorithms
          2(1), 21-26. The paper proposes the method; the test suite compares `ZhangStage` with its Table 1.
          https://www.cscjournals.org/library/manuscriptinfo.php?mc=IJEA-7
        - Brent, R. P. (1971). An algorithm with guaranteed convergence for finding a zero of a function. The
          Computer Journal 14(4), 422-425. Zhang modifies Brent's method. https://doi.org/10.1093/comjnl/14.4.422
    """

    name = "zhang_stage"
    is_bracketing = True
    version = 1

    def __init__(self, *, variant: ZhangStageVariant) -> None:
        """Configure the variant, which may also be given as a plain string; the class docstring describes each variant.

        Raises:
            ValueError: If ``variant`` is not a value of `ZhangStageVariant`.
        """
        self.variant = ZhangStageVariant(variant)

    def _solve(self, state: SolveState) -> float:  # noqa: C901 — helpers would break the step-by-step match with the paper
        """Run the iterations of the paper's section 2.2, and return the root estimate.

        The loop ends once the interval is at most ``2*xtol`` wide, or once ``f`` is 0 at an interval bound. Each
        iteration:

        - evaluates the midpoint ``c``;
        - computes the interpolated x-value ``s``, or the variant's replacement if ``s`` lies outside the interval, and
          evaluates it, unless the variant is ``"midpoint_only"`` and ``s`` lies outside the interval;
        - keeps 1 of the 3 parts of the interval.

        The variables keep the paper's names, so that the code can be compared with the paper step by step; ``fa``,
        ``fb``, ``fc`` and ``fs`` are the values of ``f`` at ``a``, ``b``, ``c`` and ``s``.
        """
        interval = state.interval
        a, fa, b, fb = interval.a, interval.fa, interval.b, interval.fb
        xtol_doubled = 2.0 * state.xtol

        while True:
            x_root = interval_root_if_converged(a, fa, b, fb, xtol_doubled)
            if x_root is not None:
                return x_root

            # --- midpoint -----------------------
            c = 0.5 * (a + b)
            fc = state.f(c)
            state.x_best = c

            # --- interpolated x-value -----------
            has_second_evaluation = True
            if fa != fc and fb != fc:
                s = self._zero_by_inverse_quadratic_interpolation(a, fa, b, fb, c, fc)
                if not a < s < b:
                    if self.variant is ZhangStageVariant.MIDPOINT_ONLY:
                        # With s = c, the interval reduction below is a bisection.
                        s = c
                        has_second_evaluation = False
                    elif self.variant is ZhangStageVariant.BISECTION:
                        if (fa > 0.0) != (fc > 0.0):
                            s = 0.5 * (a + c)
                        else:
                            s = 0.5 * (c + b)
                    else:
                        s = self._secant_zero_on_half_with_root(a, fa, b, fb, c, fc)
            else:
                s = self._secant_zero_on_half_with_root(a, fa, b, fb, c, fc)
            if has_second_evaluation:
                fs = state.f(s)
                state.x_best = s
            else:
                fs = fc

            # --- reduced interval ---------------
            # The swap ensures a <= c <= s <= b, on which the choice between the 3 parts relies.
            if c > s:
                c, fc, s, fs = s, fs, c, fc
            # A zero at c or s becomes an interval bound, which ends the solve.
            if (fc > 0.0) != (fs > 0.0) or fc == 0.0 or fs == 0.0:
                a, fa = c, fc
                b, fb = s, fs
            elif (fa > 0.0) != (fc > 0.0):
                b, fb = c, fc
            else:
                a, fa = s, fs

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _zero_by_inverse_quadratic_interpolation(
        a: float, fa: float, b: float, fb: float, c: float, fc: float
    ) -> float:
        """Return the value at 0 of the quadratic through ``(fa, a)``, ``(fb, b)`` and ``(fc, c)``.

        The 3 function values must differ. The result can lie outside ``[a, b]``.
        """
        # Each weight is a product of 2 quotients, because a product of 2 function values can underflow to 0.
        weight_a = (fb / (fa - fb)) * (fc / (fa - fc))
        weight_b = (fa / (fb - fa)) * (fc / (fb - fc))
        weight_c = (fa / (fc - fa)) * (fb / (fc - fb))
        return a * weight_a + b * weight_b + c * weight_c

    @staticmethod
    def _secant_zero_on_half_with_root(a: float, fa: float, b: float, fb: float, c: float, fc: float) -> float:
        """Return the root of a straight line through ``f`` at the bounds of 1 half of the interval.

        The half is ``[a, c]`` or ``[c, b]``, the one where ``f`` changes sign.
        """
        # The step is a fraction of the distance to c, so rounding and overflow cannot place s outside the interval.
        if (fa > 0.0) != (fc > 0.0):
            return a + (fa / (fa - fc)) * (c - a)
        else:
            return b + (fb / (fb - fc)) * (c - b)
