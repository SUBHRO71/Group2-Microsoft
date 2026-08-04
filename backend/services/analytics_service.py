"""
Dashboard analytics — implemented by the backend teammate.
"""
from datetime import datetime, date, time

from backend.database import SessionLocal, init_db
from backend.models import Event, EventStatus, Venue, VenueStatus


def _session():
    init_db()
    return SessionLocal()


def get_dashboard_stats() -> dict:
    db = _session()
    try:
        pending = (
            db.query(Event)
            .filter(Event.status.in_([EventStatus.SUBMITTED, EventStatus.UNDER_REVIEW]))
            .count()
        )
        confirmed = db.query(Event).filter(Event.status == EventStatus.CONFIRMED).count()

        today_start = datetime.combine(date.today(), time.min)
        today_end = datetime.combine(date.today(), time.max)
        venues = db.query(Venue).all()
        available = 0
        blocked = 0

        for v in venues:
            if v.status == VenueStatus.DISABLED:
                blocked += 1
                continue
            if (
                v.maintenance_start
                and v.maintenance_end
                and v.maintenance_start <= today_end
                and v.maintenance_end >= today_start
            ):
                blocked += 1
                continue
            occupied = (
                db.query(Event)
                .filter(
                    Event.venue_id == v.id,
                    Event.status == EventStatus.CONFIRMED,
                    Event.start_datetime <= today_end,
                    Event.end_datetime >= today_start,
                )
                .first()
            )
            if occupied:
                blocked += 1
            else:
                available += 1

        return {
            "pending_requests": pending,
            "confirmed_events": confirmed,
            "available_venues": available,
            "blocked_venues": blocked,
        }
    finally:
        db.close()
