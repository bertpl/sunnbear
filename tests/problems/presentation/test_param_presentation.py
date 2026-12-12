from sunnbear._core.problems.presentation import ParamPresentation


def test_param_presentation_holds_its_declarations():
    """A parameter's presentation holds its name, its symbol and its meaning; the meaning defaults to None."""
    # --- arrange / act ----------------
    declared = ParamPresentation("alpha", latex_symbol=r"\alpha", meaning=r"the exponent at $\x = 0$")
    without_meaning = ParamPresentation("m", latex_symbol="m")

    # --- assert -----------------------
    assert (declared.name, declared.latex_symbol, declared.meaning) == ("alpha", r"\alpha", r"the exponent at $\x = 0$")
    assert without_meaning.meaning is None
