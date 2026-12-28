"""This module holds the interval of a density or CDF formula whose bounds are relative distances from its root."""

# This is the base-10 exponent of the largest distance from the root to a bound along a tail, as a multiple of the
# root's distance to 0. Test problems with wider intervals are no harder.
#
# The recipes of the distributions on the whole line and on a half-line share this limit, so that related distributions
# reach equally far.
HIGHEST_LOG10_DISTANCE_ALONG_TAIL = 12.0


def interval_around_root(r: float, d1: float, d2: float) -> tuple[float, float]:
    """Return the interval ``[r - d1*|r|, r + d2*|r|]``, whose bounds lie ``d1`` and ``d2`` times ``|r|`` from the root.

    ``|r|`` is the root's distance to 0, the density's origin or the end of its support, so a distance of 1 puts the
    bound on that side exactly at 0.
    """
    return (r - d1 * abs(r), r + d2 * abs(r))
