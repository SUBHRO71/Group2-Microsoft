"""Small, dependency-free CSV persistence helpers for the prototype."""

from __future__ import annotations

import csv
import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Iterable


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def data_path(filename: str) -> Path:
    return DATA_DIR / filename


def read_rows(filename: str, fieldnames: list[str] | None = None) -> list[dict]:
    path = data_path(filename)
    if not path.exists():
        if fieldnames:
            write_rows(filename, [], fieldnames)
        return []

    with path.open("r", newline="", encoding="utf-8") as file:
        return [dict(row) for row in csv.DictReader(file)]


def write_rows(filename: str, rows: Iterable[dict], fieldnames: list[str]) -> None:
    """Atomically replace a CSV so a Streamlit rerun cannot leave a partial file."""
    path = data_path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            newline="",
            encoding="utf-8",
            delete=False,
            dir=path.parent,
            prefix=f".{path.stem}_",
            suffix=".tmp",
        ) as file:
            temp_name = file.name
            writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                writer.writerow({field: row.get(field, "") for field in fieldnames})
        os.replace(temp_name, path)
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)


def append_row(filename: str, row: dict, fieldnames: list[str]) -> dict:
    rows = read_rows(filename, fieldnames)
    rows.append(row)
    write_rows(filename, rows, fieldnames)
    return row


def next_id(rows: list[dict], field: str, prefix: str = "") -> str:
    """Generate numeric IDs for compatibility with the existing Streamlit pages."""
    numeric_ids = []
    for row in rows:
        value = str(row.get(field, ""))
        try:
            numeric_ids.append(int(value))
        except (TypeError, ValueError):
            continue
    number = max(numeric_ids, default=0) + 1
    return f"{prefix}{number}" if prefix else str(number)


def parse_datetime(value: str | datetime | None) -> datetime | None:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value))


def datetime_value(value: str | datetime) -> str:
    parsed = parse_datetime(value)
    if parsed is None:
        raise ValueError("A valid date and time is required")
    return parsed.isoformat(timespec="seconds")


def bool_value(value: str | bool | None, default: bool = False) -> bool:
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def int_value(value: str | int | None, default: int = 0) -> int:
    if value is None or value == "":
        return default
    return int(value)
