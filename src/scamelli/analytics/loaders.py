"""Data loaders for CSV, JSON, Excel, and Pandas DataFrames."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from scamelli.core import MonetaryValidationError, TransactionRecord


def load_transactions_from_csv(path: str | Path) -> list[TransactionRecord]:
    """Load transactions from a CSV file using Python's standard library."""
    from scamelli.risk.anomalies import _row_to_record

    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    records: list[TransactionRecord] = []
    with file_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise MonetaryValidationError(f"CSV file has no header row: {file_path}")
        normalized_fields = {f.strip().lower(): f for f in reader.fieldnames if f}
        for idx, raw_row in enumerate(reader, start=1):
            row = {k.strip().lower(): v for k, v in raw_row.items() if k}
            if not any(str(v).strip() for v in row.values()):
                continue
            # Support common column aliases
            if "date" not in row and "timestamp" not in row:
                for alias in ("txn_date", "transaction_date", "posted_at"):
                    if alias in normalized_fields and alias in row:
                        row["timestamp"] = row[alias]
                        break
            records.append(_row_to_record(row, idx))
    return records


def load_transactions_from_json(path: str | Path) -> list[TransactionRecord]:
    """Load transactions from a JSON array file."""
    from scamelli.risk.anomalies import _row_to_record

    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"JSON file not found: {file_path}")
    data = json.loads(file_path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "transactions" in data:
        data = data["transactions"]
    if not isinstance(data, list):
        raise MonetaryValidationError("JSON transaction file must contain a list of objects.")
    return [_row_to_record(item, idx) for idx, item in enumerate(data, start=1)]


def load_transactions_from_excel(path: str | Path, sheet_name: str | int = 0) -> list[TransactionRecord]:
    """Load transactions from an Excel file (requires optional openpyxl/pandas)."""
    from scamelli.risk.anomalies import _row_to_record

    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Excel file not found: {file_path}")
    try:
        import pandas as pd
    except ImportError as exc:
        raise ImportError(
            "Excel loading requires pandas and openpyxl. Install with: pip install scamelli[analytics]"
        ) from exc

    df = pd.read_excel(file_path, sheet_name=sheet_name)
    rows = df.to_dict(orient="records")
    return [_row_to_record({str(k).lower(): v for k, v in r.items()}, i) for i, r in enumerate(rows, 1)]


def load_transactions_from_file(path: str | Path) -> list[TransactionRecord]:
    """Dispatch loader based on file extension (.csv, .json, .xlsx/.xls)."""
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        return load_transactions_from_csv(file_path)
    if suffix == ".json":
        return load_transactions_from_json(file_path)
    if suffix in {".xlsx", ".xls"}:
        return load_transactions_from_excel(file_path)
    raise MonetaryValidationError(f"Unsupported transaction file format: {suffix}")


def load_transactions_from_dataframe(df: Any) -> list[TransactionRecord]:
    """Load transactions from a Pandas-like DataFrame."""
    from scamelli.risk.anomalies import _row_to_record

    if not hasattr(df, "to_dict"):
        raise TypeError("Expected a DataFrame with .to_dict(orient='records').")
    rows = df.to_dict(orient="records")
    return [
        _row_to_record({str(k).strip().lower(): v for k, v in row.items()}, idx)
        for idx, row in enumerate(rows, start=1)
    ]
