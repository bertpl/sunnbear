"""`PublicationRegistry` holds every shipped publication, and finds one by its citation key."""

from pathlib import Path
from typing import ClassVar

from .publication import Publication

# The folder csl_items holds the shipped CSL-JSON items: 1 file per publication, named after its citation key.
_CSL_ITEMS_DIR = Path(__file__).parent / "csl_items"
_CSL_ITEM_SUFFIX = ".csl.json"


# ==================================================================================================
#  PublicationRegistry
# ==================================================================================================
class PublicationRegistry:
    """`PublicationRegistry` holds the shipped publications, which formula categories and solvers cite by key.

    The registry loads every file of the folder ``csl_items`` the first time that it is asked for a publication, so
    neither a category nor a solver needs to know where a publication's file lives.
    """

    _publications_by_citation_key: ClassVar[dict[str, Publication] | None] = None

    @classmethod
    def publication_of(cls, citation_key: str) -> Publication:
        """Return the shipped publication with this citation key.

        Raises:
            KeyError: If no shipped publication has this citation key.
        """
        publications_by_citation_key = cls._loaded_publications_by_citation_key()
        publication = publications_by_citation_key.get(citation_key)
        if publication is None:
            raise KeyError(f"No shipped publication has the citation key {citation_key!r}.")
        else:
            return publication

    @classmethod
    def publications(cls) -> tuple[Publication, ...]:
        """Return every shipped publication, sorted by citation key."""
        publications_by_citation_key = cls._loaded_publications_by_citation_key()
        return tuple(publications_by_citation_key[key] for key in sorted(publications_by_citation_key))

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @classmethod
    def _loaded_publications_by_citation_key(cls) -> dict[str, Publication]:
        """Return the shipped publications by citation key, loading the folder ``csl_items`` on the first call.

        Raises:
            ValueError: If a file's name is not its item's citation key followed by ``.csl.json``.
        """
        if cls._publications_by_citation_key is None:
            publications_by_citation_key = {}
            for path in sorted(_CSL_ITEMS_DIR.glob(f"*{_CSL_ITEM_SUFFIX}")):
                publication = Publication.from_csl_json_file(path)
                if path.name != f"{publication.citation_key}{_CSL_ITEM_SUFFIX}":
                    raise ValueError(
                        f"PublicationRegistry: the file {path.name} holds the citation key "
                        f"{publication.citation_key!r}."
                    )
                publications_by_citation_key[publication.citation_key] = publication
            cls._publications_by_citation_key = publications_by_citation_key
        return cls._publications_by_citation_key
