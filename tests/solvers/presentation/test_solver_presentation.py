"""A `SolverPresentation` subclass registers when it presents each of its solver's configs once, and a malformed one
fails when it is defined; a config's citations are its own where it declares them, else its solver's."""

import pytest

from sunnbear._core.solvers.presentation import (
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
    SolverPresentationRegistry,
)
from sunnbear.solvers import Bisection, SolverConfig, SolverConfigRegistry, SolverRole
from tests.solvers.example_solvers import WeightedSplitSolver, define_configs_declaration

_INTRODUCES = SolverCitation("Ridders79", {PublicationRole.INTRODUCES})
_DESCRIBES = SolverCitation("Press07", {PublicationRole.DESCRIBES})


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _declare_weighted_split_config(role: SolverRole = SolverRole.USER_ACTIVE) -> SolverConfig:
    """Declare, and so register, the config of `WeightedSplitSolver` with weight 0.5, and return it."""
    module = "sunnbear.hypothetical_solvers" if role.is_builtin_only else "tests.solvers"
    config = SolverConfig(solver_cls=WeightedSplitSolver, role=role, solver_kwargs={"weight": 0.5})
    define_configs_declaration({"__module__": module, "configs": (config,)})
    return SolverConfigRegistry.config_from_id("weighted_split[weight=0.5]")


def _config_presentation(**fields: object) -> SolverConfigPresentation:
    """Return a presentation of the config with weight 0.5, with the given fields replacing the defaults."""
    return SolverConfigPresentation(
        **{"solver_kwargs": {"weight": 0.5}, "readable_name": "Weighted split", "summary": "A split.", **fields}
    )


def _define_presentation(*, left_out: tuple[str, ...] = (), **namespace: object) -> type[SolverPresentation]:
    """Define, and so register, a presentation of `WeightedSplitSolver` with the given class attributes replacing the
    defaults, and without the class attributes named in `left_out`."""
    attributes = {
        "readable_name": "Weighted split",
        "citations": (_INTRODUCES,),
        "config_presentations": (_config_presentation(),),
        **namespace,
    }
    for name in left_out:
        del attributes[name]
    return type("WeightedSplitPresentation", (SolverPresentation,), attributes, solver=WeightedSplitSolver)


# ==================================================================================================
#  Registration and citations
# ==================================================================================================
@pytest.mark.usefixtures("isolated_solver_config_registry")
def test_a_presentation_is_registered_and_gives_each_configs_citations():
    """A valid presentation is registered for its solver, and a config's citations are its own where its presentation
    declares them, else its solver's."""
    # --- arrange ----------------------
    configs = tuple(
        SolverConfig(solver_cls=WeightedSplitSolver, role=SolverRole.USER_ACTIVE, solver_kwargs={"weight": weight})
        for weight in (0.25, 0.75)
    )
    define_configs_declaration({"configs": configs})
    config_presentations = (
        _config_presentation(solver_kwargs={"weight": 0.25}),
        _config_presentation(solver_kwargs={"weight": 0.75}, citations=(_DESCRIBES,)),
    )

    # --- act --------------------------
    _define_presentation(config_presentations=config_presentations)
    presentation = SolverPresentationRegistry.presentation_of(WeightedSplitSolver)

    # --- assert -----------------------
    assert presentation in SolverPresentationRegistry.presentations()
    assert [presentation.citations_of(config) for config in configs] == [(_INTRODUCES,), (_DESCRIBES,)]


@pytest.mark.usefixtures("isolated_solver_config_registry")
@pytest.mark.parametrize(
    "role, namespace, message",
    [
        (SolverRole.USER_ACTIVE, {"left_out": ("citations",)}, "must declare citations"),
        (SolverRole.USER_ACTIVE, {"citations": (_INTRODUCES, _INTRODUCES)}, "cite Ridders79 more than once"),
        (
            SolverRole.USER_ACTIVE,
            {"citations": (_INTRODUCES, SolverCitation("Brent71", {PublicationRole.INTRODUCES}))},
            "more than 1 publication that introduces it: Ridders79, Brent71",
        ),
        (
            SolverRole.USER_ACTIVE,
            {"config_presentations": (_config_presentation(citations=(_DESCRIBES, _DESCRIBES)),)},
            "The citations of Weighted split cite Press07 more than once",
        ),
        (SolverRole.USER_ACTIVE, {"config_presentations": ()}, "presents weighted_split\\[weight=0.5\\] 0 times"),
        (
            SolverRole.USER_ACTIVE,
            {
                "config_presentations": (
                    _config_presentation(),
                    _config_presentation(solver_kwargs={"weight": 0.9}, readable_name="Other split"),
                )
            },
            "presents configs that are not registered: Other split",
        ),
        (SolverRole.BUILTIN_CORE, {}, "the core config weighted_split\\[weight=0.5\\] needs a core_short_name"),
        (
            SolverRole.USER_ACTIVE,
            {"config_presentations": (_config_presentation(core_short_name="Split"),)},
            "only a core config sets core_short_name",
        ),
    ],
)
def test_malformed_presentation_is_rejected_at_class_definition(role, namespace, message):
    """Defining a presentation that leaves out a declaration, cites a publication twice, cites 2 publications that
    introduce the method, does not present each registered config once, or misplaces ``core_short_name`` raises
    ``ValueError`` that names the defect."""
    # --- arrange ----------------------
    _declare_weighted_split_config(role)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        _define_presentation(**namespace)


@pytest.mark.usefixtures("isolated_solver_config_registry")
def test_a_second_presentation_of_a_solver_is_rejected():
    """Defining a second presentation of a solver raises ``ValueError``."""
    # --- arrange ----------------------
    _declare_weighted_split_config()
    _define_presentation()

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="WeightedSplitSolver has 2 presentations"):
        _define_presentation()


@pytest.mark.usefixtures("isolated_solver_config_registry")
def test_a_core_short_name_of_another_solver_is_rejected():
    """Defining a presentation whose core config has the ``core_short_name`` of another solver's core config raises
    ``ValueError``."""
    # --- arrange ----------------------
    _declare_weighted_split_config(SolverRole.BUILTIN_CORE)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="already has the core_short_name 'Brent'"):
        _define_presentation(config_presentations=(_config_presentation(core_short_name="Brent"),))


def test_config_presentation_of_rejects_a_config_of_another_solver():
    """Asking a presentation for the presentation of another solver's config raises ``ValueError``."""
    # --- arrange ----------------------
    presentation = SolverPresentationRegistry.presentation_of(Bisection)
    config = SolverConfigRegistry.config_from_id("toms748[k=1]")

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="toms748\\[k=1\\] is not a config of Bisection"):
        presentation.config_presentation_of(config)


# ==================================================================================================
#  SolverCitation
# ==================================================================================================
def test_a_citation_stores_its_roles_as_a_frozenset_and_says_whether_it_introduces():
    """A citation built with a set of roles holds them as a frozenset, and `introduces` says whether 1 of them is
    ``INTRODUCES``."""
    # --- act --------------------------
    citation = SolverCitation("Ridders79", {PublicationRole.INTRODUCES, PublicationRole.REPORTS_RESULTS})

    # --- assert -----------------------
    assert citation.roles == frozenset({PublicationRole.INTRODUCES, PublicationRole.REPORTS_RESULTS})
    assert (citation.introduces, _DESCRIBES.introduces) == (True, False)


def test_a_citation_without_a_role_is_rejected():
    """Building a citation with no role raises ``ValueError``."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="'Ridders79' has no role"):
        SolverCitation("Ridders79", set())
