import pytest

from sunnbear._core.utils.slugify import slugify


@pytest.mark.parametrize(
    "name, slug",
    [
        ("cubic", "cubic"),
        ("Odd power", "odd_power"),
        ("User-defined", "user_defined"),
        ("  Riemann ζ (Müller)  ", "riemann_muller"),
        ("tan(x) = x", "tan_x_equals_x"),
    ],
)
def test_slugify(name, slug):
    """Slugify lowercases, drops accents and other non-ASCII characters, writes "=" as "equals", and joins the words
    with underscores."""
    assert slugify(name) == slug
