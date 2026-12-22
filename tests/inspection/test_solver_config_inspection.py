"""`SolverConfigInspection` gives a solver config's texts from its solver's presentation, and its publications, each
resolved from its citation key."""

import pytest

from sunnbear.inspect.presentation import PublicationRole
from sunnbear.inspect.solvers import SolverConfigInspection
from sunnbear.solvers import SolverConfig, SolverConfigRegistry, SolverRole
from tests.solvers.example_solvers import WeightedSplitSolver


def test_the_inspection_of_a_core_config_gives_its_texts_and_publications():
    """The inspection of ``toms748[k=1]`` gives its names, its summary, and Alefeld et al. (1995), which introduces
    the method."""
    # --- act --------------------------
    inspection = SolverConfigInspection(SolverConfigRegistry.config_from_id("toms748[k=1]"))

    # --- assert -----------------------
    assert inspection.config.solver_id == "toms748[k=1]"
    assert (inspection.solver_readable_name, inspection.readable_name, inspection.core_short_name) == (
        "TOMS 748",
        "TOMS 748 (k=1)",
        "TOMS 748",
    )
    assert inspection.summary
    assert [cited.publication.citation_key for cited in inspection.cited_publications] == ["Alefeld95"]
    assert inspection.introducing_publication.year == 1995


def test_the_inspection_of_a_config_with_its_own_citations_gives_those():
    """The inspection of Brent's hyperbolic config gives its own publications, of which SciPy's brenth.c introduces
    the method, and not those of Brent's other config."""
    # --- act --------------------------
    inspection = SolverConfigInspection(SolverConfigRegistry.config_from_id("brent[variant='hyperbolic']"))

    # --- assert -----------------------
    assert [cited.publication.citation_key for cited in inspection.cited_publications] == [
        "Harris02",
        "Brent71",
        "Bus75",
        "Harris26",
    ]
    assert inspection.introducing_publication.citation_key == "Harris02"
    assert inspection.core_short_name is None


def test_a_config_of_a_method_that_no_publication_introduces_has_no_introducing_publication():
    """Bisection cites publications that describe it, and none that introduces it."""
    # --- act --------------------------
    inspection = SolverConfigInspection(SolverConfigRegistry.config_from_id("bisection"))

    # --- assert -----------------------
    assert inspection.cited_publications
    assert inspection.introducing_publication is None


def test_a_publication_of_an_earlier_method_is_not_later_than_the_introducing_one():
    """Each publication that a shipped config cites with the role `PublicationRole.PRECEDES` appeared in the same year
    as the publication that introduces the config's method, or in an earlier year."""
    # --- arrange ----------------------
    configs = [config for config in SolverConfigRegistry.configs() if config.role.is_builtin_only]

    # --- act --------------------------
    years_per_citation = {}
    for inspection in map(SolverConfigInspection, configs):
        for cited in inspection.cited_publications:
            if PublicationRole.PRECEDES in cited.roles:
                key = (inspection.config.solver_id, cited.publication.citation_key)
                years_per_citation[key] = (cited.publication.year, inspection.introducing_publication.year)

    # --- assert -----------------------
    assert years_per_citation
    assert [
        key
        for key, (preceding_year, introducing_year) in years_per_citation.items()
        if preceding_year > introducing_year
    ] == []


def test_a_config_whose_solver_has_no_presentation_cannot_be_inspected():
    """Building the inspection of a config whose solver has no presentation raises ``ValueError``."""
    # --- arrange ----------------------
    config = SolverConfig(solver_cls=WeightedSplitSolver, role=SolverRole.USER_ACTIVE, solver_kwargs={"weight": 0.5})

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="WeightedSplitSolver has no presentation"):
        SolverConfigInspection(config)
