"""Venue views backed by the CSV repositories."""

from __future__ import annotations

from datetime import date, datetime, time

from backend.csv_store import bool_value, int_value, parse_datetime
from backend.repositories import bookings, maintenance, venues


def _overlaps(start_a: datetime, end_a: datetime, start_b: datetime, end_b: datetime) -> bool:
    return start_a < end_b and start_b < end_a


def get_venues() -> list[dict]:
    return [
        {
            "id": int(venue["venue_id"]) if str(venue["venue_id"]).isdigit() else venue["venue_id"],
            "name": venue["name"],
            "capacity": int_value(venue.get("capacity")),
            "type": venue.get("venue_type", ""),
        }
        for venue in venues.get_all_venues()
        if bool_value(venue.get("is_active"), True)
    ]


def get_venues_status() -> list[dict]:
    today_start = datetime.combine(date.today(), time.min)
    today_end = datetime.combine(date.today(), time.max)
    result = []

    for venue in venues.get_all_venues():
        venue_id = venue["venue_id"]
        maintenance_active = any(
            record.get("venue_id") == venue_id
            and record.get("status") in {"Scheduled", "Active"}
            and _overlaps(
                today_start,
                today_end,
                parse_datetime(record["start_datetime"]),
                parse_datetime(record["end_datetime"]),
            )
            for record in maintenance.load_maintenance()
        )

        today_booking = next(
            (
                booking
                for booking in bookings.load_bookings()
                if booking.get("venue_id") == venue_id
                and booking.get("status") == "Confirmed"
                and _overlaps(
                    today_start,
                    today_end,
                    parse_datetime(booking["start_datetime"]),
                    parse_datetime(booking["end_datetime"]),
                )
            ),
            None,
        )

        if not bool_value(venue.get("is_active"), True) or maintenance_active:
            status_label, status_emoji = "Under Renovation", "🟠"
            booking_label = None
        elif today_booking:
            start = parse_datetime(today_booking["start_datetime"])
            end = parse_datetime(today_booking["end_datetime"])
            status_label, status_emoji = "Occupied", "🔴"
            booking_label = f"{start.strftime('%H:%M')}–{end.strftime('%H:%M')}"
        else:
            status_label, status_emoji, booking_label = "Available", "🟢", None

        result.append(
            {
                "name": venue["name"],
                "capacity": int_value(venue.get("capacity")),
                "status_label": status_label,
                "status_emoji": status_emoji,
                "today_booking": booking_label,
            }
        )
    return result


def get_venue_schedule_today() -> list[dict]:
    """Return confirmed bookings for today's calendar view."""
    today = date.today()
    rows = []
    for booking in bookings.load_bookings():
        start = parse_datetime(booking["start_datetime"])
        if booking.get("status") != "Confirmed" or start.date() != today:
            continue
        end = parse_datetime(booking["end_datetime"])
        venue = venues.get_venue(booking["venue_id"])
        rows.append(
            {
                "Venue": venue["name"] if venue else "Unknown venue",
                "Time": f"{start.strftime('%H:%M')} - {end.strftime('%H:%M')}",
                "Event": booking["event_name"],
                "Status": booking["status"],
            }
        )
    return sorted(rows, key=lambda row: (row["Venue"], row["Time"]))
