"""Confirmed-booking CSV repository."""

from __future__ import annotations

from datetime import datetime

from backend.csv_store import append_row, datetime_value, next_id, read_rows, write_rows


BOOKING_FIELDS = [
    "booking_id",
    "request_id",
    "venue_id",
    "event_name",
    "expected_attendees",
    "start_datetime",
    "end_datetime",
    "status",
    "confirmed_by",
    "confirmed_at",
    "cancelled_by",
    "cancelled_at",
    "cancellation_reason",
]


def load_bookings() -> list[dict]:
    return read_rows("bookings.csv", BOOKING_FIELDS)


def save_bookings(bookings: list[dict]) -> None:
    write_rows("bookings.csv", bookings, BOOKING_FIELDS)


def add_booking(booking: dict) -> dict:
    bookings = load_bookings()
    booking = dict(booking)
    booking.setdefault("booking_id", next_id(bookings, "booking_id"))
    booking.setdefault("status", "Confirmed")
    booking.setdefault("confirmed_at", datetime_value(datetime.now()))
    for field in ("cancelled_by", "cancelled_at", "cancellation_reason"):
        booking.setdefault(field, "")
    if booking["status"] != "Confirmed":
        raise ValueError("New bookings must start as Confirmed")
    if any(row.get("request_id") == str(booking.get("request_id")) for row in bookings):
        raise ValueError("A request can create only one booking")
    return append_row("bookings.csv", booking, BOOKING_FIELDS)


def get_booking(booking_id: str | int) -> dict | None:
    value = str(booking_id)
    return next((row for row in load_bookings() if row.get("booking_id") == value), None)


def get_all_bookings() -> list[dict]:
    return load_bookings()


def cancel_booking(booking_id: str | int, cancelled_by: str | int = "", reason: str = "") -> dict:
    bookings = load_bookings()
    value = str(booking_id)
    for index, booking in enumerate(bookings):
        if booking.get("booking_id") == value:
            if booking.get("status") != "Confirmed":
                raise ValueError(f"Booking {booking_id} is not confirmed")
            booking.update(
                {
                    "status": "Cancelled",
                    "cancelled_by": str(cancelled_by),
                    "cancelled_at": datetime_value(datetime.now()),
                    "cancellation_reason": reason or "Cancelled by organizer",
                }
            )
            bookings[index] = booking
            save_bookings(bookings)
            return booking
    raise ValueError(f"Booking {booking_id} not found")
