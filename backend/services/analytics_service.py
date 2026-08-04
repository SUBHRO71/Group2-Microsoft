"""Dashboard statistics computed from CSV data."""

from datetime import date, datetime, time

from backend.csv_store import bool_value, parse_datetime, read_rows
from backend.repositories import bookings, maintenance, venues


def _overlaps(start_a, end_a, start_b, end_b):
    return start_a < end_b and start_b < end_a


def get_dashboard_stats() -> dict:
    pending = sum(1 for row in read_rows("booking_requests.csv") if row.get("status") == "Pending")
    confirmed = sum(1 for row in bookings.load_bookings() if row.get("status") == "Confirmed")

    today_start = datetime.combine(date.today(), time.min)
    today_end = datetime.combine(date.today(), time.max)
    available = 0
    blocked = 0

    for venue in venues.get_all_venues():
        if not bool_value(venue.get("is_active"), True):
            blocked += 1
            continue
        venue_id = venue["venue_id"]
        maintenance_block = any(
            row.get("venue_id") == venue_id
            and row.get("status") in {"Scheduled", "Active"}
            and _overlaps(
                today_start,
                today_end,
                parse_datetime(row["start_datetime"]),
                parse_datetime(row["end_datetime"]),
            )
            for row in maintenance.load_maintenance()
        )
        booking_block = any(
            row.get("venue_id") == venue_id
            and row.get("status") == "Confirmed"
            and _overlaps(
                today_start,
                today_end,
                parse_datetime(row["start_datetime"]),
                parse_datetime(row["end_datetime"]),
            )
            for row in bookings.load_bookings()
        )
        if maintenance_block or booking_block:
            blocked += 1
        else:
            available += 1

    return {
        "pending_requests": pending,
        "confirmed_events": confirmed,
        "available_venues": available,
        "blocked_venues": blocked,
    }
