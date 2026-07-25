"""
File profiler — Step 4.

Polars reads the uploaded file and builds a lightweight "data ID card".

Django parallel: a utility / service function (not a view).
Keep this free of FastAPI/HTTP so it's easy to test and reuse.
"""

from pathlib import Path
from typing import Any, Dict, List

import polars as pl


def _load_frame(path: Path) -> pl.DataFrame:
    """
    Read a local file into a Polars DataFrame.

    Polars API (similar spirit to pandas):
      pl.read_csv / read_parquet / read_json / read_excel
    """
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pl.read_csv(path, infer_schema_length=10_000)
    if suffix == ".tsv":
        return pl.read_csv(path, separator="\t", infer_schema_length=10_000)
    if suffix == ".parquet":
        return pl.read_parquet(path)
    if suffix == ".json":
        # NDJSON or array-of-objects JSON
        try:
            return pl.read_ndjson(path)
        except Exception:
            return pl.read_json(path)
    if suffix == ".xlsx":
        # Needs: pip install fastexcel
        return pl.read_excel(path)
    raise ValueError(f"unsupported_format:{suffix}")


def _sample_values(series: pl.Series, limit: int = 5) -> List[Any]:
    values: List[Any] = []
    for value in series.drop_nulls().head(limit).to_list():
        # JSON-safe-ish: stringify exotic types
        if isinstance(value, (str, int, float, bool)) or value is None:
            values.append(value)
        else:
            values.append(str(value))
    return values


def profile_file(storage_path: str) -> Dict[str, Any]:
    """
    Build a profile dict for one file on disk.

    Example output shape:
    {
      "row_count": 2,
      "column_count": 2,
      "columns": [
        {
          "name": "date",
          "dtype": "Utf8",
          "null_count": 0,
          "null_pct": 0.0,
          "sample_values": ["2024-01-01"],
          "stats": null
        },
        ...
      ]
    }
    """
    path = Path(storage_path)
    if not path.is_file():
        raise FileNotFoundError(str(path))

    df = _load_frame(path)
    row_count = df.height
    columns: List[Dict[str, Any]] = []

    for name in df.columns:
        series = df.get_column(name)
        null_count = int(series.null_count())
        null_pct = round((null_count / row_count) * 100, 2) if row_count else 0.0

        col_profile: Dict[str, Any] = {
            "name": name,
            "dtype": str(series.dtype),
            "null_count": null_count,
            "null_pct": null_pct,
            "sample_values": _sample_values(series),
            "stats": None,
        }

        # Numeric columns get cheap summary stats
        if series.dtype.is_numeric() and row_count > 0:
            non_null = series.drop_nulls()
            if non_null.len() > 0:
                col_profile["stats"] = {
                    "min": _json_number(non_null.min()),
                    "max": _json_number(non_null.max()),
                    "mean": _json_number(non_null.mean()),
                }

        columns.append(col_profile)

    return {
        "row_count": row_count,
        "column_count": len(df.columns),
        "columns": columns,
    }


def _json_number(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, float):
        return round(value, 6)
    return value
