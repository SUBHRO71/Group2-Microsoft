"""Seed CSV files for demo and development."""

from __future__ import annotations

from backend.repositories import booking_requests, bookings, maintenance, venues


def seed_if_empty() -> None:
    """Keep checked-in CSV seed data intact and create an empty schema if needed."""
    # Repository loaders create missing CSV files with their headers.
    venues.load_venues()
    maintenance.load_maintenance()
    booking_requests.load_requests()
    bookings.load_bookings()
