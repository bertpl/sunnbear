"""The directory and file names of the formula catalog carry each node's number and name."""

import re

import pytest

import sunnbear._core.problems.catalog as catalog
from sunnbear._core.problems.core import Formula, FormulaRegistry
from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode
from sunnbear._core.utils.slugify import slugify

_CATALOG_PREFIX = f"{catalog.__name__}."

# A catalog directory or file name is a letter (``c`` for a category, ``f`` for a formula), a 2-digit
# number and a slug.
_NAME_PATTERN = re.compile(r"(?P<kind>[cf])(?P<number>[0-9]{2})_(?P<slug>[a-z0-9_]+)")


def _catalog_nodes() -> list[FormulaTaxonomyNode]:
    """Return every registered category and formula whose class is defined inside the catalog."""
    nodes = [*FormulaRegistry.categories(), *FormulaRegistry.formulas()]
    return [node for node in nodes if type(node).__module__.startswith(_CATALOG_PREFIX)]


def _accepted_slugs(node: FormulaTaxonomyNode) -> set[str]:
    """Return the slugs that a module name may carry for `node`: its `name_slug`, and the same slug with each possessive
    "'s" written as "s", as in ``topologists_sine`` for "topologist's sine"."""
    return {node.name_slug, slugify(node.name.replace("'s", "s"))}


@pytest.mark.parametrize("node", _catalog_nodes(), ids=lambda node: type(node).__name__)
def test_catalog_path_matches_number_and_names(node):
    """Each part of the module path is ``c<NN>_<slug>`` (a category) or ``f<NN>_<slug>`` (the formula itself), with a
    slug that `_accepted_slugs` accepts."""
    # --- arrange ----------------------
    parts = type(node).__module__.removeprefix(_CATALOG_PREFIX).split(".")
    categories = {category.number: category for category in FormulaRegistry.categories()}
    node_kind = "f" if isinstance(node, Formula) else "c"

    # --- act --------------------------
    matches = [_NAME_PATTERN.fullmatch(part) for part in parts]

    # --- assert -----------------------
    assert all(matches), f"catalog path {parts} has a part that is not c<NN>_<slug> or f<NN>_<slug>"
    assert [m["kind"] for m in matches] == ["c"] * (len(parts) - 1) + [node_kind]
    assert tuple(int(m["number"]) for m in matches) == node.number
    nodes_on_path = [*(categories[node.number[:i]] for i in range(1, len(node.number))), node]
    for match, node_on_path in zip(matches, nodes_on_path, strict=True):
        assert match["slug"] in _accepted_slugs(node_on_path), (parts, match["slug"])


def test_catalog_holds_categories_and_formulas():
    """Assert that the catalog contains both a category and a formula.

    Without both, `test_catalog_path_matches_number_and_names` could pass vacuously.
    """
    # --- act --------------------------
    nodes = _catalog_nodes()

    # --- assert -----------------------
    assert any(isinstance(node, Formula) for node in nodes)
    assert any(not isinstance(node, Formula) for node in nodes)
