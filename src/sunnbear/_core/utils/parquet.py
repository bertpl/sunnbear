"""`parquet_file_content` converts a table to the content of a Parquet file."""

import io
from typing import Any

import polars as pl

# Tables are written at the highest standard zstd level: a table of an artifact is written once, by the maintainer, and
# downloaded by every user, so size matters more than writing time. The archive of an artifact compresses its files
# again, but gains little on tables that are compressed already.
_ZSTD_LEVEL = 19


def parquet_file_content(table: pl.DataFrame | dict[str, list[Any]]) -> bytes:
    """Return `table`, a data frame or its column names mapped to their values, as the content of a Parquet file."""
    buffer = io.BytesIO()
    pl.DataFrame(table).write_parquet(buffer, compression="zstd", compression_level=_ZSTD_LEVEL)
    return buffer.getvalue()
