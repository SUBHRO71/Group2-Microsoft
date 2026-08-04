"""Venue CSV repository."""

from __future__ import annotations

from datetime import datetime

from backend.csv_store import append_row, datetime_value, next_id, read_rows, write_rows


VENUE_FIELDS = [
    "venue_id",
    "name",
    "venue_type",
    "capacity",
    "location",
    "amenities",
    "is_active",
    "created_at",
]


def load_venues() -> list[dict]:
    return read_rows("venues.csv", VENUE_FIELDS)


def save_venues(venues: list[dict]) -> None:
    write_rows("venues.csv", venues, VENUE_FIELDS)


def get_all_venues() -> list[dict]:
    return sorted(load_venues(), key=lambda venue: venue.get("name", "").lower())


def get_venue(venue_name_or_id: str | int) -> dict | None:
    """Find by ID first, then by case-insensitive name for old callers."""
    value = str(venue_name_or_id).strip()
    venues = load_venues()
    by_id = next((venue for venue in venues if venue.get("venue_id") == value), None)
    if by_id:
        return by_id
    return next(
        (venue for venue in venues if venue.get("name", "").strip().lower() == value.lower()),
        None,
    )


def get_venue_by_name(venue_name: str) -> dict | None:
    return get_venue(venue_name)


def add_venue(venue: dict) -> dict:
    venues = load_venues()
    venue = dict(venue)
    venue.setdefault("venue_id", next_id(venues, "venue_id"))
    venue.setdefault("is_active", "true")
    venue.setdefault("created_at", datetime_value(datetime.now()))
    if not venue.get("name") or not venue.get("capacity"):
        raise ValueError("Venue name and positive capacity are required")
    if get_venue(venue["name"]):
        raise ValueError(f"Venue '{venue['name']}' already exists")
    return append_row("venues.csv", venue, VENUE_FIELDS)


def update_venue(venue: dict) -> dict:
    venue = dict(venue)
    venue_id = str(venue.get("venue_id", venue.get("id", "")))
    if not venue_id:
        raise ValueError("venue_id is required")
    venues = load_venues()
    for index, current in enumerate(venues):
        if current.get("venue_id") == venue_id:
            updated = {**current, **venue, "venue_id": venue_id}
            venues[index] = updated
            save_venues(venues)
            return updated
    raise ValueError(f"Venue {venue_id} not found")
