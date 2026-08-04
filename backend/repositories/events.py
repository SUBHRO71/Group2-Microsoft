"""Backward-compatible aliases for the former events repository name."""

from backend.repositories.bookings import (
    add_booking as add_event,
    cancel_booking as cancel_event,
    get_all_bookings as get_all_events,
    get_booking as get_event,
    load_bookings as load_events,
    save_bookings as save_events,
)

__all__ = [
    "load_events",
    "save_events",
    "add_event",
    "get_all_events",
    "get_event",
    "cancel_event",
]
