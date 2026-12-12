"""`OtherEffectOfC` is a way of applying ``c`` that no other subclass of `EffectOfC` describes."""

from .base import EffectOfC


# ==================================================================================================
#  OtherEffectOfC
# ==================================================================================================
class OtherEffectOfC(EffectOfC):
    """`OtherEffectOfC` is a way of applying ``c`` that no other subclass of `EffectOfC` describes.

    A formula that applies ``c`` in a way of its own declares it with a sentence for a reader. The declaration gives no
    shifts of the curve, and only the formula's own test cases check it.
    """

    def __init__(self, *, sentence: str) -> None:
        """Hold the sentence for a reader that describes the way of applying ``c``.

        The sentence names the way and gives no amount, as in "Rotates the function.".
        """
        self._sentence = sentence

    @property
    def sentence(self) -> str:
        """Return the way of applying ``c`` as a sentence for a reader, as the formula gave it."""
        return self._sentence
