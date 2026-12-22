"""Every shipped formula has a stable id, and `stable_ids.csv` lists every stable id ever given.

A test compares the list with the shipped formulas, so it fails when a stable id changes by mistake, or when the id of a
removed formula is given to another formula. The list's columns are:

- ``stable_id``: the value of `Formula.stable_id`;
- ``status``: ``active`` while a shipped formula has the id, and ``retired`` once its formula is removed.

Never delete a line from the list: without the line of a removed formula, no test fails when its id is given to another
formula.
"""

import csv
import random
import re
import string
from collections import Counter
from pathlib import Path

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.class_origin import is_sunnbear_module

_STABLE_ID_LIST_PATH = Path(__file__).with_name("stable_ids.csv")

# A stable id starts with a letter, so that no tool reads an id as a number.
_STABLE_ID_PATTERN = re.compile(r"[a-z][a-z0-9]{7}")

_SHIPPED_FORMULAS = [formula for formula in FormulaRegistry.formulas() if is_sunnbear_module(type(formula).__module__)]


def _read_stable_id_list() -> list[tuple[str, str]]:
    """Return the lines of `stable_ids.csv`, as pairs of a stable id and its status."""
    with _STABLE_ID_LIST_PATH.open(newline="") as file:
        return [(line["stable_id"], line["status"]) for line in csv.DictReader(file)]


def _generate_unused_stable_id() -> str:
    """Return a random stable id that `stable_ids.csv` does not hold."""
    listed_ids = {stable_id for stable_id, _ in _read_stable_id_list()}
    while True:
        stable_id = random.choice(string.ascii_lowercase) + "".join(
            random.choices(string.ascii_lowercase + string.digits, k=7)
        )
        if stable_id not in listed_ids:
            return stable_id


def test_generated_stable_id_matches_the_pattern_and_is_unused():
    """A generated stable id matches `_STABLE_ID_PATTERN` and is not in `stable_ids.csv`."""
    # --- act --------------------------
    stable_id = _generate_unused_stable_id()

    # --- assert -----------------------
    assert _STABLE_ID_PATTERN.fullmatch(stable_id)
    assert stable_id not in {listed_id for listed_id, _ in _read_stable_id_list()}


@pytest.mark.parametrize("formula", _SHIPPED_FORMULAS, ids=lambda formula: type(formula).__name__)
def test_shipped_formula_has_a_stable_id(formula):
    """Each shipped formula's stable id matches `_STABLE_ID_PATTERN`."""
    # --- act / assert -----------------
    assert _STABLE_ID_PATTERN.fullmatch(formula.stable_id or ""), (
        f"{formula.label} has the stable id {formula.stable_id!r}; for a new formula, declare stable_id = "
        f'"{_generate_unused_stable_id()}" and add it to {_STABLE_ID_LIST_PATH.name}'
    )


def test_list_holds_each_id_once_in_order_with_a_known_status():
    """The list is sorted by id, holds no id twice, and gives each the status ``active`` or ``retired``."""
    # --- act --------------------------
    lines = _read_stable_id_list()

    # --- assert -----------------------
    listed_ids = [stable_id for stable_id, _ in lines]
    assert listed_ids == sorted(listed_ids)
    assert [stable_id for stable_id, count in Counter(listed_ids).items() if count > 1] == []
    assert {status for _, status in lines} <= {"active", "retired"}


def test_active_ids_of_the_list_are_those_of_the_shipped_formulas():
    """The list's active ids are exactly the stable ids of the shipped formulas."""
    # --- arrange ----------------------
    shipped_ids = {formula.stable_id for formula in _SHIPPED_FORMULAS}

    # --- act --------------------------
    active_ids = {stable_id for stable_id, status in _read_stable_id_list() if status == "active"}

    # --- assert -----------------------
    assert active_ids - shipped_ids == set(), (
        f"no shipped formula has the ids {active_ids - shipped_ids}: undo the change of a formula's id, or mark the "
        "id of a removed formula as retired"
    )
    assert shipped_ids - active_ids == set(), (
        f"the ids {shipped_ids - active_ids} of shipped formulas are not active in the list: add the id of a new "
        "formula to the list, and give a formula whose id is retired a new stable id"
    )
