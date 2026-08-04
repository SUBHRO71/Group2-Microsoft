"""Venue-maintenance CSV repository."""

from __future__ import annotations

from datetime import datetime

from backend.csv_store import append_row, datetime_value, next_id, read_rows, write_rows
from backend.repositories.venues import get_venue


MAINTENANCE_FIELDS = [
    "maintenance_id",
    "venue_id",
    "start_datetime",
    "end_datetime",
    "reason",
    "status",
    "created_by",
    "created_at",
]


def load_maintenance() -> list[dict]:
    return read_rows("maintenance.csv", MAINTENANCE_FIELDS)


def save_maintenance(records: list[dict]) -> None:
    write_rows("maintenance.csv", records, MAINTENANCE_FIELDS)


def add_maintenance(
    venue: str | int | dict,
    start: datetime | str,
    end: datetime | str,
    reason: str,
    created_by: str | int = "1",
) -> dict:
    venue_id = venue.get("venue_id") if isinstance(venue, dict) else None
    if venue_id is None:
        venue_obj = get_venue(venue)
        venue_id = venue_obj.get("venue_id") if venue_obj else None
    if not venue_id:
        raise ValueError(f"Venue {venue!r} not found")
    start_value = datetime_value(start)
    end_value = datetime_value(end)
    if start_value >= end_value:
        raise ValueError("Maintenance end must be after start")
    records = load_maintenance()
    record = {
        "maintenance_id": next_id(records, "maintenance_id"),
        "venue_id": str(venue_id),
        "start_datetime": start_value,
        "end_datetime": end_value,
        "reason": reason.strip() or "Operational maintenance",
        "status": "Scheduled",
        "created_by": str(created_by),
        "created_at": datetime_value(datetime.now()),
    }
    return append_row("maintenance.csv", record, MAINTENANCE_FIELDS)


def remove_maintenance(maintenance_id: str | int) -> dict:
    records = load_maintenance()
    value = str(maintenance_id)
    for index, record in enumerate(records):
        if record.get("maintenance_id") == value:
            record["status"] = "Cancelled"
            records[index] = record
            save_maintenance(records)
            return record
    raise ValueError(f"Maintenance {maintenance_id} not found")


def get_all_maintenance() -> list[dict]:
    return load_maintenance()


def get_maintenance_for_venue(venue_id: str | int) -> list[dict]:
    value = str(venue_id)
    return [record for record in load_maintenance() if record.get("venue_id") == value]
