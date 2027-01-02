"""The `Formula` base class: hand-written function families plus generation metadata.

A formula owns three parameter layers with distinct roles: the recipe-given
``p`` tuple (bound once per test problem, and chosen deliberately to set that test problem's properties),
the Monte-Carlo parameter ``c`` (varied per benchmark run), and — downstream,
never stored here — the tolerance ``xtol``.

Concrete formulas subclass `Formula` and implement 3 small hooks
(`parametrized_fun`, `interval_bounds`, `recipes`); everything mechanical — numba
compilation (once per formula, see `Formula._compiled_formula`), identity
construction, candidate assembly and enumeration, registration — lives on the
base class, so a formula class contains nothing but the mathematics. Subclasses
register themselves on definition (``__init_subclass__``), which also lets
downstream users implement formulas for their own use cases without touching the package.

What a reader sees of a formula, such as its LaTeX, is declared in a separate class, a subclass of
`FormulaPresentation` in the package `sunnbear._core.problems.presentation`; a formula needs none to build and solve
test problems.
"""

import functools
import inspect
from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import ClassVar

import numba

from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE

from .identity import ProblemId
from .param_tuple_building import ParamTupleBuilder
from .params import DEDUP_DIGITS, ParamConditionsEnum, ParamRecipe, ParamTupleValidity, deduplicate_param_tuples
from .precomputed_param_tuples import PrecomputedParamTuplesStore
from .registry import FormulaRegistry
from .taxonomy import FormulaTaxonomyNode
from .test_cases import FormulaTestCase
from .test_problem import CandidateTestProblem
from .types import XCFun, XFun


# ==================================================================================================
#  Formula
# ==================================================================================================
class Formula(FormulaTaxonomyNode, ABC):
    """A `Formula` holds one hand-written formula: its mathematics and the metadata to build candidate test problems.

    Class attributes:
        number: The formula's place in the taxonomy, e.g. ``(2, 2, 1)``; its parent category is
            ``number[:-1]``, and every formula belongs to a category, so the number has at least
            2 elements.
        name: Display name, e.g. "Odd power".
        stable_id: An internal random string that identifies the formula's mathematical function, or None. The stable
            id stays the same when the formula's number or name changes, when the formula moves to another
            publication, or when a mistake in it is corrected; only a different mathematical function gets a new
            stable id. Every shipped formula has a stable id; a user's formula needs none.

            No 2 registered formulas can have the same stable id, and a subclass of a formula doesn't inherit it. The
            id is for linking data to the formula, not for display.
        param_names: The names of the formula's parameters, in tuple-position order, such as ``("alpha", "b")``. Every
            recipe and every hook signature is validated against them, and they label ids and reports. Empty for a
            formula without parameters.
        param_conditions: The `ParamConditionsEnum` classes with the conditions that `check_param_tuple_validity`
            checks: the formula's own enum, which stands right above its class, and each enum that it shares with other
            formulas. The catalog shows the note of each condition, in the order of this tuple. Empty for a formula
            that accepts every parameter tuple.
        jit: Whether `parametrized_fun` is numba-compiled (default) — set
            False for formulas numba cannot compile.
        test_cases: The formula's own test cases (`FormulaTestCase`), which
            the generic formula test runs; every registered formula must
            declare at least 1.
    """

    stable_id: ClassVar[str | None] = None
    param_names: ClassVar[tuple[str, ...]] = ()
    param_conditions: ClassVar[tuple[type[ParamConditionsEnum], ...]] = ()
    jit: ClassVar[bool] = True
    test_cases: ClassVar[tuple[FormulaTestCase, ...]] = ()
    # populated lazily per concrete class by _compiled_formula (annotation only — no value,
    # so the `in cls.__dict__` cache check below is not satisfied by this declaration)
    _compiled_formula_cache: ClassVar["Callable[..., float]"]

    def __init_subclass__(cls, **kwargs: object) -> None:
        """Validate every concrete subclass and register it with `FormulaRegistry`, at class definition.

        `inspect.isabstract` cannot decide concreteness here, because this hook runs before the ABC
        machinery records the new class's abstract methods.

        Raises:
            TypeError: If `param_names` or `param_conditions` is not a tuple, as when the parentheses around 1 item lack
                the comma, or if `param_conditions` holds anything else than subclasses of `ParamConditionsEnum`.
            ValueError: If a name in `param_names` is not a Python identifier, as the signatures of the hooks need.
        """
        super().__init_subclass__(**kwargs)
        # a subclass of another formula is a formula of its own, so it doesn't inherit that formula's stable id
        if "stable_id" not in cls.__dict__:
            cls.stable_id = None
        if not isinstance(cls.param_names, tuple):
            raise TypeError(f"{cls.__name__} declares param_names as {cls.param_names!r}; it must be a tuple of names.")
        for name in cls.param_names:
            if not name.isidentifier():
                raise ValueError(f"A formula parameter's name must be a Python identifier (got {name!r}).")
        if not isinstance(cls.param_conditions, tuple):
            raise TypeError(
                f"{cls.__name__} declares param_conditions as {cls.param_conditions!r}; it must be a tuple of "
                "subclasses of ParamConditionsEnum."
            )
        for conditions in cls.param_conditions:
            if not (isinstance(conditions, type) and issubclass(conditions, ParamConditionsEnum)):
                raise TypeError(
                    f"{cls.__name__} declares {conditions!r} in param_conditions, which must be a tuple of "
                    "subclasses of ParamConditionsEnum."
                )
        is_concrete = not any(
            getattr(getattr(cls, name), "__isabstractmethod__", False) for name in Formula.__abstractmethods__
        )
        if is_concrete:
            cls._validate_number_and_name(min_number_length=2)
            FormulaRegistry.register_formula(cls)

    # --------------------------------------------------------------------------
    #  Hooks implemented per formula
    # --------------------------------------------------------------------------
    @staticmethod
    @abstractmethod
    def parametrized_fun(x: float, c: float, *params: float) -> float:
        """The formula itself, in fully parametrized form ``f(x, c, p1, p2, ...)``.

        A plain ``@staticmethod`` (no ``self`` — numba must be able to compile
        it as a free function). Parameters arrive as runtime arguments, never
        as closure state: compilation (when `jit` is set) then happens once per
        formula rather than once per candidate — see `_compiled_formula`.

        Overrides must **name** their parameters (``(x, c, p1, p2)``), matching
        `param_names`; the ``*params`` here is only this base declaration being
        generic over arity. See `_declared_hook_param_names`.
        """

    @abstractmethod
    def interval_bounds(self, *params: float) -> tuple[float, float]:
        """Return the bracketing x-interval ``(a, b)``: ``f`` changes sign between ``a`` and ``b``.

        Overrides must name their parameters, as for `parametrized_fun`. A formula whose interval
        does not depend on its parameters returns a fixed one, wide enough for the calibrated c-range.
        """

    @abstractmethod
    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipes, grids or tables, that describe the candidate parameter tuples.

        The order matters where recipes overlap: among near-duplicate tuples, the one from the
        first recipe is kept (see `build_all_candidates`).
        """

    def check_param_tuple_validity(self, *params: float) -> ParamTupleValidity:
        """Accept a parameter tuple, or reject it and name the condition that it violates (default: accept all).

        This default is generic over arity; an override must name its
        parameters, as for `parametrized_fun`. An override has 1 ``if`` per condition, and returns only conditions from
        the enums in `param_conditions`.

        An override can call `_has_opposite_signs_at_bounds`, after checking that ``f`` is defined at both bounds.
        """
        return ParamTupleValidity.new_valid()

    # --------------------------------------------------------------------------
    #  Framework-owned assembly
    # --------------------------------------------------------------------------
    def param_dict_to_tuple(self, params: dict[str, float]) -> tuple[float, ...]:
        """Resolve a name-keyed parameter dict to positional order (`param_names`).

        Raises:
            ValueError: If `params`'s keys are not exactly `param_names`.
        """
        if set(params) != set(self.param_names):
            raise ValueError(
                f"{type(self).__name__}: params {sorted(params)} do not match param_names {list(self.param_names)}."
            )
        return tuple(params[name] for name in self.param_names)

    @classmethod
    def all_param_conditions(cls) -> tuple[ParamConditionsEnum, ...]:
        """Return each condition on the formula's parameters, in the order of the enums in `param_conditions`."""
        return tuple(condition for conditions in cls.param_conditions for condition in conditions)

    def _compiled_formula(self) -> Callable[..., float]:
        """Return this formula's ``parametrized_fun``, numba-compiled at most once per class.

        Subtle by necessity — the choices here, and why:

        - **Cached on the concrete class, not the instance or this base**: all
          instances (and all candidates) of one formula share one compiled
          artifact, which is the point of the parametrized-function design —
          compile cost scales with the number of formulas (~100s), not the
          number of candidates (~100 000s). Closure-level jitting would also
          defeat numba's on-disk cache entirely (dynamically created closures
          have no cache locator).
        - **``cls.__dict__`` membership check, not ``hasattr``**: ``hasattr``
          would find a *parent* class's cached artifact through inheritance
          and wrongly reuse it for a subclass with a different
          ``parametrized_fun``.
        - **Guard against a ``self`` parameter**: the ABC cannot enforce that
          the override is a ``@staticmethod``; a plain method would surface
          later as an inscrutable numba typing error about ``self``, so it is
          rejected here with an actionable message.
        - **Lazy (first bind), not at class definition**: importing the catalog
          must stay cheap; numba decoration and compilation are only paid by
          processes that bind a parameter tuple of the formula.
        - **Compiled when the formula is first bound, not at its first call**:
          the explicit all-float64 signature makes numba compile at decoration,
          which happens in the first `bind_xc_fun` or `bind_x_fun`. The first
          call usually happens inside `Solver.solve`, whose flop-counting
          context replaces the functions of the `math` module with counting
          wrappers, and numba cannot compile a call to those.
        """
        cls = type(self)
        if "_compiled_formula_cache" not in cls.__dict__:
            fn = cls.parametrized_fun
            param_names = _declared_hook_param_names(fn, cls.__name__, "parametrized_fun", n_leading=2)
            if cls.jit:
                signature = f"float64({', '.join(['float64'] * (2 + len(param_names)))})"
                cls._compiled_formula_cache = numba.njit(signature)(fn)
            else:
                cls._compiled_formula_cache = fn
        return cls._compiled_formula_cache

    def build_candidate(self, param_values: "tuple[float, ...]") -> CandidateTestProblem:
        """Build one candidate test problem for a bound parameter tuple."""
        problem_id = ProblemId(self.number, self.param_names, tuple(param_values))
        a, b = self.interval_bounds(*problem_id.param_values)
        return CandidateTestProblem(id=problem_id, formula=self, a=a, b=b)

    def bind_xc_fun(self, values: "tuple[float, ...]") -> XCFun:
        """Bind a parameter tuple over the once-per-class compiled body, yielding ``f(x, c)``."""
        compiled = self._compiled_formula()

        def xc_fun(x: float, c: float) -> float:
            """Evaluate the formula with its parameter tuple bound."""
            return compiled(x, c, *values)

        return xc_fun

    def bind_x_fun(self, values: "tuple[float, ...]", c: float) -> XFun:
        """Bind a parameter tuple *and* `c` in one closure over the compiled body, yielding ``f(x)``.

        Deliberately not a wrapper around `bind_xc_fun`: this is the solver hot
        path, so it costs one Python call per evaluation rather than two.
        """
        compiled = self._compiled_formula()

        def x_fun(x: float) -> float:
            """Evaluate the formula with its parameter tuple and c bound."""
            return compiled(x, c, *values)

        return x_fun

    @property
    def param_tuple_builder(self) -> ParamTupleBuilder:
        """Return the builder that selects the combinations of a recipe that this formula may turn into tuples.

        The builder never uses the precomputed tuples; `build_param_tuples` uses them where they exist.
        """
        return ParamTupleBuilder(check_validity=self.check_param_tuple_validity)

    def build_param_tuples(self, recipe: ParamRecipe) -> tuple[tuple[float, ...], ...]:
        """Return the valid parameter tuples of 1 of the formula's recipes, in the order of the recipe's combinations.

        For a recipe with an `n_tuples`, these are `n_tuples` of its valid combinations, spread evenly.

        They are the precomputed ones that sunnbear ships, if there are any. Otherwise, the library max-div picks them
        at the first call for the recipe on this formula object, which can take long (the docstring of `ParamRecipe`
        says how long), and they can differ slightly between platforms.

        Precomputed tuples that are no longer valid, because the formula's check
        changed, are left out.

        Raises:
            ValueError: If fewer valid combinations are found than the recipe's `n_tuples`.
        """
        if recipe.n_tuples is None or self.stable_id is None:
            precomputed_entry = None
        else:
            precomputed_entry = PrecomputedParamTuplesStore.load().find(self.stable_id, recipe)
        if precomputed_entry is not None:
            combination_indices = precomputed_entry.combination_indices
        else:
            combination_indices = self._select_combination_indices(recipe)
        combinations = map(recipe.combination_at, combination_indices)
        return tuple(combination for combination in combinations if self.check_param_tuple_validity(*combination))

    def build_all_candidates(self, digits: int = DEDUP_DIGITS) -> "tuple[CandidateTestProblem, ...]":
        """Build every candidate this formula defines: recipe tuples, filtered and deduplicated.

        Candidates come back in the order of the recipes and of each recipe's tuples, and **among
        near-duplicates the tuple from the earliest recipe in `recipes` is kept**. The tuples go
        through 3 passes, in this order:

        1. **Validity.** First, `build_param_tuples` drops the tuples that the
           formula rejects. Otherwise, the next pass could keep a rejected tuple
           and drop a valid near-duplicate that comes after it.
        2. **Near-duplicate removal** at `digits` significant digits
           (`deduplicate_param_tuples`), which collapses values that differ
           only because of float rounding error. This happens on the parameter tuples, before identities
           exist: the formula number is the same for every tuple here, so it
           carries no information for the collapse.
        3. **Construction** (identities included), so the per-candidate work is
           paid only for survivors.

        Eager rather than lazy, and validating: a malformed formula fails here,
        at corpus-build time, instead of somewhere downstream. See
        `_validate_recipes` for what is checked.

        Args:
            digits: Significant digits at which two parameter tuples count as
                the same test problem.

        Raises:
            ValueError: In any of these cases:

                - a recipe disagrees with `param_names`;
                - `param_names` disagrees with `parametrized_fun`'s signature;
                - fewer valid combinations are found than a recipe's `n_tuples`;
                - no candidate passes `check_param_tuple_validity`.
        """
        recipes = self.recipes()
        self._validate_recipes(recipes)
        self._validate_param_name_consistency()

        if recipes:
            param_tuples = [p for recipe in recipes for p in self.build_param_tuples(recipe)]
        else:
            # a formula without parameters has 1 parameter tuple, the empty one
            param_tuples = [()]
        candidates = [
            self.build_candidate(param_values) for param_values in deduplicate_param_tuples(param_tuples, digits)
        ]

        if not candidates:
            raise ValueError(
                f"Formula {type(self).__name__} produced no candidates: every parameter tuple was "
                "rejected by check_param_tuple_validity. A formula that contributes nothing is a bug."
            )
        return tuple(candidates)

    # --------------------------------------------------------------------------
    #  Validation
    # --------------------------------------------------------------------------
    def _validate_recipes(self, recipes: "tuple[ParamRecipe, ...]") -> None:
        """Check that every recipe's parameter names agree with `param_names`.

        Axis order determines tuple order, which lands positionally on
        `parametrized_fun` — so axes declared in the wrong order silently
        transpose parameter values rather than failing. This check makes that
        impossible; it needs no introspection, so it holds for every formula. A
        formula that declares parameters but defines no recipes is rejected here
        too, since it can never materialize a tuple.

        Raises:
            ValueError: If a recipe's parameter names disagree with `param_names`, or if
                `param_names` is non-empty but no recipes are defined.
        """
        for recipe in recipes:
            if recipe.param_names() != self.param_names:
                raise ValueError(
                    f"Formula {type(self).__name__} declares the parameters {self.param_names} but a recipe gives "
                    f"{recipe.param_names()}; recipe parameter names must match the declared parameters, in order."
                )
        if not recipes and self.param_names:
            raise ValueError(
                f"Formula {type(self).__name__} declares the parameters {self.param_names} but defines no recipes."
            )

    def _validate_param_name_consistency(self) -> None:
        """Check that `param_names` matches the signature of every hook that receives the tuple.

        Independent of the recipes: this catches drift between the declaration
        (`param_names`) and the implementations — `parametrized_fun`, `interval_bounds`,
        and `check_param_tuple_validity` when overridden. Those hooks must name their
        parameters rather than take ``*params``; see `_declared_hook_param_names`
        for why that is required rather than merely conventional.

        Raises:
            ValueError: If a hook's parameter names disagree with `param_names`.
            TypeError: If a hook's signature is malformed (``*params``, or a
                non-static `parametrized_fun`).
        """
        cls = type(self)
        hooks: list[tuple[str, Callable[..., object], int]] = [
            ("parametrized_fun", cls.parametrized_fun, 2),  # after (x, c)
            ("interval_bounds", cls.interval_bounds, 1),  # after self
        ]
        if cls.check_param_tuple_validity is not Formula.check_param_tuple_validity:
            hooks.append(("check_param_tuple_validity", cls.check_param_tuple_validity, 1))  # after self
        for hook, fun, n_leading in hooks:
            signature_names = _declared_hook_param_names(fun, cls.__name__, hook, n_leading)
            if signature_names != self.param_names:
                raise ValueError(
                    f"Formula {cls.__name__} declares the parameters {self.param_names} but "
                    f"{hook} takes {signature_names}; the two must agree."
                )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    # The cache is not an attribute of the formula, because a formula is pickled with each test problem that is sent to
    # another process, and the cache would then be pickled too.
    @functools.cache  # noqa: B019 -- the formulas that the cache keeps alive are few
    def _select_combination_indices(self, recipe: ParamRecipe) -> tuple[int, ...]:
        """Return the indices that `param_tuple_builder` selects for this recipe, selected once per formula object."""
        return self.param_tuple_builder.select_combination_indices(recipe)

    def _has_opposite_signs_at_bounds(self, *params: float) -> bool:
        """Return whether ``f`` is negative at one bound of the interval and positive at the other, at ``c = 0``.

        The parameter tuple must make ``f`` defined at both bounds. An ``f`` that raises `OverflowError` at a bound has
        no valid value there, so the result is then False.
        """
        a, b = self.interval_bounds(*params)
        try:
            value_at_a = self.parametrized_fun(a, 0.0, *params)
            value_at_b = self.parametrized_fun(b, 0.0, *params)
        except OverflowError:
            return False
        # the product of the 2 values can underflow to 0 or overflow, so each sign is compared on its own
        return value_at_a < 0.0 < value_at_b or value_at_b < 0.0 < value_at_a

    def _has_values_within_limit_at_bounds(self, *params: float) -> bool:
        """Return whether ``abs(f)`` is at most `HIGHEST_ABS_FUNCTION_VALUE` at both bounds, at ``c = 0``.

        The result is False where ``f`` is infinite or NaN at a bound, or raises `OverflowError` there.
        """
        for bound in self.interval_bounds(*params):
            try:
                abs_value = abs(self.parametrized_fun(bound, 0.0, *params))
            except OverflowError:
                return False
            # a NaN makes the comparison False
            if not abs_value <= HIGHEST_ABS_FUNCTION_VALUE:
                return False
        return True


def _declared_hook_param_names(fun: "Callable[..., object]", owner: str, hook: str, n_leading: int) -> tuple[str, ...]:
    """Return a hook's parameter names after its `n_leading` fixed arguments.

    The concrete-signature gate for formula hooks: every hook that receives the
    parameter tuple positionally must *name* its parameters, so that the
    declaration (`Formula.param_names`), the implementation, and the recipes
    can all be checked against one another. A ``*params`` signature would be
    unintrospectable and silently exempt that formula from the cross-checks.

    Args:
        fun: The hook to inspect.
        owner: Formula class name, for error messages.
        hook: Hook name, for error messages.
        n_leading: Fixed leading arguments to skip — ``self`` for a method,
            ``(x, c)`` for `Formula.parametrized_fun`.

    Raises:
        TypeError: If the signature takes ``*params`` instead of naming them,
            or (for `parametrized_fun`) is a plain method rather than a
            ``@staticmethod``.
    """
    parameters = list(inspect.signature(fun).parameters.values())
    if hook == "parametrized_fun" and parameters and parameters[0].name == "self":
        raise TypeError(
            f"{owner}.parametrized_fun must be a @staticmethod taking (x, c, p1, ...); "
            "it appears to be a plain method (first parameter is 'self')."
        )
    if any(p.kind is inspect.Parameter.VAR_POSITIONAL for p in parameters):
        raise TypeError(
            f"{owner}.{hook} must name its parameters (e.g. '{hook}(..., p1, p2)') rather than take *params; "
            "named parameters are what let the declaration, the implementation and the recipes be cross-checked."
        )
    return tuple(p.name for p in parameters[n_leading:])
