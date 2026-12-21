"""This module re-exports `Publication`, which holds a publication that a formula category or a solver cites.

A `Publication` holds 1 CSL-JSON item, the data model of the Citation Style Language, from which a citation processor
renders the citation. A reader gets a formula's publication from `FormulaCategory.publication` or
`FormulaInspection.publication`, and a solver config's publications from `SolverConfigInspection`.
"""

from ._core.publications import Publication

__all__ = ["Publication"]
