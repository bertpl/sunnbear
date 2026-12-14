"""This package holds the helpers of formulas in several categories of the standard function families.

The package holds the signed offset of x from a formula's root, ``u = x - c - r``, for a formula of the form
``F(r + u) - F(r)``, and the presentation note that explains how ``u`` is computed.
"""

from .offset_from_root import offset_from_root, offset_from_root_note

__all__ = ["offset_from_root", "offset_from_root_note"]
