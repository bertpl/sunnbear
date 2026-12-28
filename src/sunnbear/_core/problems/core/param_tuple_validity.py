"""This module holds the result of the check of a parameter tuple, and the conditions that the result can name.

`Formula.check_param_tuple_validity` returns a `ParamTupleValidity`. A check can reject a tuple only by naming the
condition that the tuple violates, a member of a `ParamConditionsEnum`, and each member holds the note that explains it
to a reader. So a check can't have a condition without a note.
"""

from dataclasses import dataclass
from enum import Enum


# ==================================================================================================
#  ParamConditionsEnum
# ==================================================================================================
class ParamConditionsEnum(Enum):
    r"""`ParamConditionsEnum` is the base class of the enums that hold the conditions on a formula's parameters.

    Each member is 1 condition. Its name states the whole condition, and its value is the note for a reader, a text in
    sunnbear's LaTeX notation, with its math as ``$…$``::

        class OddPowerParamConditions(ParamConditionsEnum):
            P_IS_ODD_AND_POSITIVE = r"$\param{p}$ is an odd integer of at least 1"

    A condition that joins several parameters is 1 member. A note writes each constant of the formula's code as its
    numeric value, not as the constant's name in the code.
    """

    def __init_subclass__(cls, **kwargs: object) -> None:
        """Check that no 2 members have the same note, because Python would make the 2nd one an alias of the 1st.

        Raises:
            ValueError: If 2 members have the same note.
        """
        super().__init_subclass__(**kwargs)
        aliases = [name for name, member in cls.__members__.items() if member.name != name]
        if aliases:
            raise ValueError(f"{cls.__name__}: the conditions {aliases} have the same note as an earlier condition.")

    @property
    def note(self) -> str:
        """Return the note that explains the condition to a reader, in sunnbear's LaTeX notation."""
        return self.value


# ==================================================================================================
#  ParamTupleValidity
# ==================================================================================================
@dataclass(frozen=True)
class ParamTupleValidity:
    """`ParamTupleValidity` says whether a parameter tuple is valid, and otherwise which condition it violates.

    As a `bool`, it is True for a valid tuple. Build it with `valid` or `invalid`.

    Attributes:
        violated_condition: The condition that the tuple violates, or None for a valid tuple. A tuple that violates
            several conditions gives the 1st one that the check finds.
    """

    violated_condition: ParamConditionsEnum | None

    def __bool__(self) -> bool:
        """Return whether the tuple is valid."""
        return self.violated_condition is None

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def valid(cls) -> "ParamTupleValidity":
        """Return the result for a valid parameter tuple."""
        return cls(None)

    @classmethod
    def invalid(cls, violated_condition: ParamConditionsEnum) -> "ParamTupleValidity":
        """Return the result for a parameter tuple that violates `violated_condition`."""
        return cls(violated_condition)
