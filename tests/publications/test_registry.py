"""`PublicationRegistry` loads every shipped publication from the folder ``csl_items``, and every shipped publication is
cited and holds a valid CSL-JSON item."""

import json
from pathlib import Path

import jsonschema
import pytest

import sunnbear._core.publications.registry as registry_module
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.publications import PublicationRegistry
from sunnbear._core.solvers.presentation import SolverPresentationRegistry
from sunnbear.solvers import SolverConfigRegistry

# The published JSON schema of CSL-JSON; csl_schema/README.md names its source.
_CSL_DATA_SCHEMA_PATH = Path(__file__).parent / "csl_schema" / "csl-data.json"


# ==================================================================================================
#  Lookup
# ==================================================================================================
def test_publication_of_finds_a_shipped_publication_by_its_citation_key():
    """`PublicationRegistry.publication_of` returns the shipped publication whose item has the citation key."""
    # --- act --------------------------
    publication = PublicationRegistry.publication_of("Ridders79")

    # --- assert -----------------------
    assert (publication.citation_key, publication.year) == ("Ridders79", 1979)


def test_publication_of_rejects_an_unknown_citation_key():
    """For a citation key of no shipped publication, `PublicationRegistry.publication_of` raises ``KeyError``."""
    # --- act / assert -----------------
    with pytest.raises(KeyError, match="'Nobody99'"):
        PublicationRegistry.publication_of("Nobody99")


def test_a_file_named_after_another_citation_key_is_rejected(tmp_path, monkeypatch):
    """Loading a CSL-JSON file whose name is not its item's citation key raises ``ValueError``."""
    # --- arrange ----------------------
    item = {"id": "Dowell71", "type": "article-journal", "title": "A title", "issued": {"date-parts": [[1971]]}}
    (tmp_path / "Dowell72.csl.json").write_text(json.dumps(item), encoding="utf-8")
    monkeypatch.setattr(registry_module, "_CSL_ITEMS_DIR", tmp_path)
    monkeypatch.setattr(PublicationRegistry, "_publications_by_citation_key", None)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"Dowell72\.csl\.json holds the citation key 'Dowell71'"):
        PublicationRegistry.publications()


# ==================================================================================================
#  The shipped publications
# ==================================================================================================
def test_every_shipped_publication_is_cited_by_a_category_or_a_solver():
    """Every shipped publication is the publication of a formula category, or cited by a built-in solver or config, and
    every citation key that a category, solver or config names is shipped."""
    # --- arrange ----------------------
    category_keys = {
        category.publication.citation_key for category in FormulaRegistry.categories() if category.publication
    }
    solver_keys = set()
    for config in SolverConfigRegistry.configs():
        presentation = SolverPresentationRegistry.presentation_of(config.solver_cls)
        if presentation is not None:
            solver_keys |= {citation.citation_key for citation in presentation.citations_of(config)}

    # --- act --------------------------
    shipped_keys = {publication.citation_key for publication in PublicationRegistry.publications()}

    # --- assert -----------------------
    assert shipped_keys == category_keys | solver_keys


def test_every_shipped_publication_is_a_valid_csl_json_item():
    """Every shipped publication's item is valid against the published CSL-JSON schema.

    A consumer that renders a citation ignores a field that it does not know, so a misspelled field would leave a part
    of the citation out without an error; the schema allows no field that it does not define.
    """
    # --- arrange ----------------------
    schema = json.loads(_CSL_DATA_SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = jsonschema.Draft7Validator(schema)

    # --- act --------------------------
    items = [publication.csl_item for publication in PublicationRegistry.publications()]
    errors = [f"{error.path}: {error.message}" for error in validator.iter_errors(items)]

    # --- assert -----------------------
    assert errors == []
