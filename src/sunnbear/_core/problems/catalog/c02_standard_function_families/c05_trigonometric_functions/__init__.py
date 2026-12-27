"""This category holds the trigonometric functions sine, cosine, tangent and secant, and the inverse sine and tangent.

The trigonometric functions give behaviors absent from the other families:

- many roots at equal distances;
- a root so close to an extremum that it nearly forms a double root;
- an interval in which roots and poles alternate.

The sine, the cosine and the tangent take ``0.5*pi*x`` as their argument, so that their zeros, extrema and poles lie
at integers. The secant takes ``x`` itself, so its extrema lie at the multiples of ``pi``. Its poles lie at the odd
multiples of ``pi/2``, and no float lies exactly on a pole.

Scaling ``x`` further would add nothing: the benchmark's ``xtol`` is a fixed fraction of the interval's width, so a
formula on a wider interval gives the same problem as a steeper formula on a narrower one.

The formulas differ in how ``c`` enters:

- **`Sine`, `TangentAcrossPoles` and `InverseTangent` shift ``x`` by ``c``.** The function keeps its form, and ``c``
  moves its roots, its poles or its step.
- **`Cosine` scales ``x`` about the maximum at 0.** A shift of ``x`` would move that maximum, and the root on its
  other side, across the lower bound into the interval.
- **`Secant` shifts ``x`` by a positive ``c``, and stretches ``x`` about its pole at ``pi/2`` for a negative one.** A
  shift by a negative ``c`` would move that pole toward the interval.
- **`TangentBetweenPoles` and `InverseSine` add ``c`` to the function value.** A shift of ``x`` would move a pole or an
  edge of the domain into the interval. Both formulas divide the function by its value at the upper bound, so that
  every candidate of a formula has the same c-range.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_sine,
    f02_cosine,
    f03_tangent_between_its_poles,
    f04_tangent_across_its_poles,
    f05_secant,
    f06_inverse_sine,
    f07_inverse_tangent,
)


class TrigonometricFunctions(FormulaCategory):
    """`TrigonometricFunctions` is the category of the trigonometric functions and their inverses."""

    number = (2, 5)
    name = "Trigonometric functions"
    description = (
        r"The trigonometric functions $\sin$, $\cos$, $\tan$ and $\sec$, and the inverses $\arcsin$ and $\arctan$. The "
        r"sine has many roots at equal distances, the cosine a root close to a maximum, and the tangent and the secant "
        r"have poles just outside the interval or inside it; $\arcsin$ has an infinite slope at the edges of its "
        r"domain, and $\arctan$ is a step whose tails flatten slowly."
    )
