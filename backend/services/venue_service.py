"""
Venue business logic — implemented by the backend teammate.
"""
from datetime import datetime, date, time

from sqlalchemy.orm import joinedload

from backend.database import SessionLocal, init_db
from backend.models import Event, EventStatus, Venue, VenueStatus


def _session():
    init_db()
    return SessionLocal()


def get_venues() -> list[dict]:
    db = _session()
    try:
        venues = db.query(Venue).order_by(Venue.name).all()
        return [
            {
                "id": v.id,
                "name": v.name,
                "capacity": v.capacity,
                "type": v.type.value,
            }
            for v in venues
        ]
    finally:
        db.close()


def get_venues_status() -> list[dict]:
    db = _session()
    try:
        today_start = datetime.combine(date.today(), time.min)
        today_end = datetime.combine(date.today(), time.max)
        venues = db.query(Venue).order_by(Venue.name).all()
        result = []

        for v in venues:
            if v.status == VenueStatus.DISABLED or (
                v.maintenance_start and v.maintenance_end
                and v.maintenance_start <= today_end
                and v.maintenance_end >= today_start
            ):
                status_label = "Under Renovation"
                status_emoji = "🟠"
                today_booking = None
            else:
                active = (
                    db.query(Event)
                    .filter(
                        Event.venue_id == v.id,
                        Event.status == EventStatus.CONFIRMED,
                        Event.start_datetime <= today_end,
                        Event.end_datetime >= today_start,
                    )
                    .first()
                )
                if active:
                    status_label = "Occupied"
                    status_emoji = "🔴"
                    today_booking = (
                        f"{active.start_datetime.strftime('%H:%M')}–"
                        f"{active.end_datetime.strftime('%H:%M')}"
                    )
                else:
                    status_label = "Available"
                    status_emoji = "🟢"
                    today_booking = None

            entry = {
                "name": v.name,
                "capacity": v.capacity,
                "status_label": status_label,
                "status_emoji": status_emoji,
                "today_booking": today_booking,
            }
            result.append(entry)
        return result
    finally:
        db.close()


def get_venue_schedule_today() -> list[dict]:
    """All venue bookings for today — used by the calendar view."""
    db = _session()
    try:
        today_start = datetime.combine(date.today(), time.min)
        today_end = datetime.combine(date.today(), time.max)
        events = (
            db.query(Event)
            .options(joinedload(Event.venue))
            .filter(
                Event.status.in_([EventStatus.SUBMITTED, EventStatus.CONFIRMED]),
                Event.start_datetime <= today_end,
                Event.end_datetime >= today_start,
            )
            .order_by(Event.venue_id, Event.start_datetime)
            .all()
        )
        rows = []
        for e in events:
            rows.append(
                {
                    "Venue": e.venue.name,
                    "Time": f"{e.start_datetime.strftime('%H:%M')}–{e.end_datetime.strftime('%H:%M')}",
                    "Event": e.title,
                    "Status": e.status.value,
                }
            )
        return rows
    finally:
        db.close()
