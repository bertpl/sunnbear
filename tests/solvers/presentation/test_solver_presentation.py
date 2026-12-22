"""A `SolverPresentation` subclass that presents each of its solver's configs once is registered, and a malformed one
raises when it is defined; a config's citations are its own where it declares them, else its solver's."""

import pytest

from sunnbear._core.solvers.presentation import (
    CoreSolverGroup,
    PublicationRole,
    SolverCitation,
    SolverConfigPresentation,
    SolverPresentation,
    SolverPresentationRegistry,
)
from sunnbear.solvers import Bisection, SolverConfig, SolverConfigRegistry, SolverRole
from tests.solvers.example_solvers import WeightedSplitSolver, define_configs_declaration

_INTRODUCING_CITATION = SolverCitation("Ridders79", {PublicationRole.INTRODUCES})
_DESCRIBING_CITATION = SolverCitation("Press07", {PublicationRole.DESCRIBES})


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


def _define_presentation(*, left_out_attributes: tuple[str, ...] = (), **namespace: object) -> type[SolverPresentation]:
    """Define, and so register, a presentation of `WeightedSplitSolver` with the given class attributes replacing the
    defaults, and without the class attributes named in `left_out_attributes`."""
    attributes = {
        "readable_name": "Weighted split",
        "citations": (_INTRODUCING_CITATION,),
        "config_presentations": (_config_presentation(),),
        **namespace,
    }
    for name in left_out_attributes:
        del attributes[name]
    return type("WeightedSplitPresentation", (SolverPresentation,), attributes, solver=WeightedSplitSolver)


# ==================================================================================================
#  Registration and citations
# ==================================================================================================
@pytest.mark.usefixtures("isolated_solver_registries")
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
        _config_presentation(solver_kwargs={"weight": 0.75}, citations=(_DESCRIBING_CITATION,)),
    )

    # --- act --------------------------
    _define_presentation(config_presentations=config_presentations)
    presentation = SolverPresentationRegistry.presentation_of(WeightedSplitSolver)

    # --- assert -----------------------
    assert presentation in SolverPresentationRegistry.presentations()
    assert [presentation.citations_of(config) for config in configs] == [
        (_INTRODUCING_CITATION,),
        (_DESCRIBING_CITATION,),
    ]


@pytest.mark.usefixtures("isolated_solver_registries")
@pytest.mark.parametrize(
    "role, namespace, message",
    [
        (SolverRole.USER_ACTIVE, {"left_out_attributes": ("citations",)}, "must declare citations"),
        (
            SolverRole.USER_ACTIVE,
            {"citations": (_INTRODUCING_CITATION, _INTRODUCING_CITATION)},
            "cite Ridders79 more than once",
        ),
        (
            SolverRole.USER_ACTIVE,
            {"citations": (_INTRODUCING_CITATION, SolverCitation("Brent71", {PublicationRole.INTRODUCES}))},
            "more than 1 publication that introduces the method: Ridders79, Brent71",
        ),
        (
            SolverRole.USER_ACTIVE,
            {"config_presentations": (_config_presentation(citations=(_DESCRIBING_CITATION, _DESCRIBING_CITATION)),)},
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
        (
            SolverRole.BUILTIN_CORE,
            {"config_presentations": (_config_presentation(core_short_name="Split"),)},
            "the core config weighted_split\\[weight=0.5\\] needs a core_group",
        ),
        (
            SolverRole.USER_ACTIVE,
            {"config_presentations": (_config_presentation(core_group=CoreSolverGroup.OTHER),)},
            "only a core config sets core_group",
        ),
        (
            SolverRole.BUILTIN_CORE,
            {
                "config_presentations": (
                    _config_presentation(core_short_name="Brent", core_group=CoreSolverGroup.BRENT),
                )
            },
            "already has the core_short_name 'Brent'",
        ),
    ],
)
def test_malformed_presentation_is_rejected_at_class_definition(role, namespace, message):
    """Defining a presentation that leaves out a declaration, cites a publication twice, cites 2 publications that
    introduce the method, does not present each registered config once, misplaces ``core_short_name`` or
    ``core_group``, or repeats another solver's ``core_short_name`` raises ``ValueError`` that names the defect."""
    # --- arrange ----------------------
    _declare_weighted_split_config(role)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        _define_presentation(**namespace)


@pytest.mark.usefixtures("isolated_solver_registries")
def test_a_second_presentation_of_a_solver_is_rejected():
    """Defining a second presentation of a solver raises ``ValueError``."""
    # --- arrange ----------------------
    _declare_weighted_split_config()
    _define_presentation()

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="WeightedSplitSolver has 2 presentations"):
        _define_presentation()


def test_required_declarations_are_the_class_attributes_without_a_default():
    """`_REQUIRED_DECLARATIONS` names each class attribute of `SolverPresentation` without a default, except
    `solver_cls`."""
    # --- arrange / act ----------------
    without_default = {name for name in SolverPresentation.__annotations__ if not hasattr(SolverPresentation, name)}

    # --- assert -----------------------
    assert set(SolverPresentation._REQUIRED_DECLARATIONS) == without_default - {"solver_cls"}


@pytest.mark.usefixtures("isolated_solver_registries")
def test_config_presentation_of_rejects_a_config_registered_after_the_presentation():
    """Asking a presentation for a config of its solver that was registered after the presentation was defined raises
    ``ValueError``."""
    # --- arrange ----------------------
    _declare_weighted_split_config()
    presentation_cls = _define_presentation()
    later_config = SolverConfig(
        solver_cls=WeightedSplitSolver, role=SolverRole.USER_ACTIVE, solver_kwargs={"weight": 0.9}
    )
    define_configs_declaration({"configs": (later_config,)})

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"has no presentation of weighted_split\[weight=0\.9\]"):
        SolverPresentationRegistry.presentation_of(presentation_cls.solver_cls).config_presentation_of(
            SolverConfigRegistry.config_from_id("weighted_split[weight=0.9]")
        )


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
def test_a_citation_stores_its_roles_as_a_frozenset():
    """A citation built with a set of roles holds them as a frozenset."""
    # --- act --------------------------
    citation = SolverCitation("Ridders79", {PublicationRole.INTRODUCES, PublicationRole.REPORTS_RESULTS})

    # --- assert -----------------------
    assert citation.roles == frozenset({PublicationRole.INTRODUCES, PublicationRole.REPORTS_RESULTS})


def test_a_citation_without_a_role_is_rejected():
    """Building a citation with no role raises ``ValueError``."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="'Ridders79' has no role"):
        SolverCitation("Ridders79", set())
