import pytest

from sunnbear._core.problems.presentation import PLAIN_MARKER_MACROS, LatexTemplate


# ==================================================================================================
#  Names in the text
# ==================================================================================================
def test_placeholder_names_follow_their_first_use():
    """A template lists each parameter that its placeholders name once, in the order of first use."""
    # --- arrange / act ----------------
    template = LatexTemplate(r"\param{m} \x + (1 - \param{m}) \x^{\param{p}} + \c")

    # --- assert -----------------------
    assert template.placeholder_names == ("m", "p")


def test_marker_names_follow_their_first_use():
    r"""A template lists the arguments of its ``\tmp`` and ``\fn`` markers once, in the order of first use across both
    markers, with 1 level of braces in an argument."""
    # --- arrange / act ----------------
    template = LatexTemplate(r"\fn{g}(\tmp{u}) + \tmp{t_{1}} \tmp{u} / \fn{g}(\param{b})")

    # --- assert -----------------------
    assert template.temporary_variables_and_functions == (("fn", "g"), ("tmp", "u"), ("tmp", "t_{1}"))


@pytest.mark.parametrize(
    "text",
    [
        r"\param{1m} \x",  # the name is no identifier
        r"\param m",  # the name has no braces
        r"\tmp u",
        r"\fn{} + \x",  # the argument is empty
    ],
)
def test_malformed_command_is_rejected(text):
    r"""A ``\param``, ``\tmp`` or ``\fn`` without a well-formed argument is rejected when the template is built."""
    with pytest.raises(ValueError, match="no well-formed argument"):
        LatexTemplate(text)


def test_longer_command_is_not_a_marker():
    r"""A LaTeX command whose name only starts with a marker's name, such as ``\fnsymbol``, is not a marker."""
    # --- arrange / act ----------------
    template = LatexTemplate(r"\fnsymbol{1} + \tmpx")

    # --- assert -----------------------
    assert template.temporary_variables_and_functions == ()


@pytest.mark.parametrize(
    "text, expected",
    [
        (r"\x - \c", True),
        (r"2^\c", True),
        (r"\tmp{u} \cdot \param{c}", False),  # neither a longer command nor a parameter is the marker
        (r"a \\c", False),  # the line break ``\\`` stands before a plain c
    ],
)
def test_has_c_marker_finds_the_marker_of_c(text, expected):
    r"""`has_c_marker` is true exactly for a text with the marker ``\c``."""
    assert LatexTemplate(text).has_c_marker is expected


@pytest.mark.parametrize(
    "text, expected",
    [
        pytest.param(r"\sin(\x) + 2", ((r"\sin", 0), (r"\x", 0)), id="no_argument"),
        pytest.param(r"\frac{1}{2} \x", ((r"\frac", 2), (r"\x", 0)), id="2_arguments"),
        pytest.param(r"\f {a} {b}", ((r"\f", 2),), id="spaces_between_the_arguments"),
        pytest.param(r"\f{a^{b_{c}}}", ((r"\f", 1),), id="braces_in_an_argument"),
        pytest.param(r"\f{\g{1}{2}}", ((r"\f", 1), (r"\g", 2)), id="command_in_an_argument"),
        pytest.param(r"\f{a} + \f{b} + \f{a}{b}", ((r"\f", 1), (r"\f", 2)), id="each_pair_once"),
        pytest.param(r"\f{\}}{b}", ((r"\f", 2), (r"\}", 0)), id="escaped_brace_in_an_argument"),
        pytest.param(r"\f{a", ((r"\f", 0),), id="unclosed_argument"),
        pytest.param(r"a \\x", (("\\\\", 0),), id="line_break_before_a_letter"),
    ],
)
def test_commands_come_with_their_numbers_of_arguments(text, expected):
    """A template lists each command with the number of arguments in braces that follow it, once per pair."""
    assert LatexTemplate(text).commands_with_argument_counts == expected


# ==================================================================================================
#  Substitution
# ==================================================================================================
def test_substitute_wraps_each_replacement_in_prm_with_its_name():
    r"""Each placeholder becomes ``\prm{name}{…}``, also where 2 names share a LaTeX, and the rest of the text stays."""
    # --- arrange ----------------------
    template = LatexTemplate(r"\param{m} \x + (1 - \param{m}) \x^{\param{n_max}} + \c")

    # --- act --------------------------
    latex = template.substitute({"m": "(-0.5)", "n_max": "(-0.5)", "unused": "w"})

    # --- assert -----------------------
    assert latex == r"\prm{m}{(-0.5)} \x + (1 - \prm{m}{(-0.5)}) \x^{\prm{n_max}{(-0.5)}} + \c"


def test_substitute_rejects_a_missing_name():
    """A placeholder whose name the substitutions do not hold is reported."""
    with pytest.raises(ValueError, match=r"\['p'\]"):
        LatexTemplate(r"\param{m} \x^{\param{p}}").substitute({"m": "m"})


@pytest.mark.parametrize(
    "text, expected",
    [
        # a value after a digit, another value or an exponent gets a dot
        (r"1.5 \param{a} \x", r"1.5 \cdot \prm{a}{2} \x"),
        (r"\frac{1}{2 \param{a} + 1}", r"\frac{1}{2 \cdot \prm{a}{2} + 1}"),
        (r"\param{a} \param{b}", r"\prm{a}{2} \cdot \prm{b}{(-3)}"),
        (r"\param{a}^2 \param{b}", r"\prm{a}{2}^2 \cdot \prm{b}{(-3)}"),
        (r"\tmp{u}^{2} \param{b}", r"\tmp{u}^{2} \cdot \prm{b}{(-3)}"),
        # a value after anything else gets none
        (r"\x^{\param{a}} - \param{b} (\param{a} + \c)", r"\x^{\prm{a}{2}} - \prm{b}{(-3)} (\prm{a}{2} + \c)"),
        (r"\text{if } \param{a} \text{ is odd}", r"\text{if } \prm{a}{2} \text{ is odd}"),
        (r"\log_2 \param{a}", r"\log_2 \prm{a}{2}"),
    ],
)
def test_substitute_values_separates_a_value_from_a_number_before_it(text, expected):
    r"""A value after a number gets ``\cdot`` before it, and a value after anything else gets none."""
    # --- act --------------------------
    latex = LatexTemplate(text).substitute_values({"a": "2", "b": "(-3)"})

    # --- assert -----------------------
    assert latex == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        (r"\param{s}^2", r"(\prm{s}{10^{1.5}})^2"),
        (r"\param{s} ^{\param{a}}", r"(\prm{s}{10^{1.5}}) ^{\prm{a}{2}}"),
        (r"\param{a}^2 + \param{b}^2", r"\prm{a}{2}^2 + \prm{b}{(-3)}^2"),
        (r"\x^{\param{s}} + \param{s}", r"\x^{\prm{s}{10^{1.5}}} + \prm{s}{10^{1.5}}"),
    ],
)
def test_substitute_values_puts_a_power_before_an_exponent_in_parentheses(text, expected):
    """A value written as a power gets parentheses where an exponent follows it; any other value gets none."""
    # --- act --------------------------
    latex = LatexTemplate(text).substitute_values({"a": "2", "b": "(-3)", "s": "10^{1.5}"})

    # --- assert -----------------------
    assert latex == expected


def test_plain_marker_macros_define_every_marker():
    """The plain definitions cover the 5 markers, each as plain LaTeX."""
    assert dict(PLAIN_MARKER_MACROS) == {
        r"\x": "x",
        r"\c": "c",
        r"\tmp": "#1",
        r"\fn": "#1",
        r"\prm": r"\@secondoftwo{#1}{#2}",
    }
