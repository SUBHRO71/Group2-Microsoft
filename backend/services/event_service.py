"""
Event business logic — implemented by the backend teammate.
Streamlit calls these only through router.py.
"""
from datetime import datetime, date, time, timedelta

from sqlalchemy.orm import joinedload

from backend.database import SessionLocal, init_db
from backend.models import (
    Event,
    EventCategory,
    EventStatus,
    Review,
    ReviewDecision,
    User,
    UserRole,
    Venue,
    VenueStatus,
)


def _session():
    init_db()
    return SessionLocal()


def _response(status: str, message: str, **extra) -> dict:
    return {"status": status, "message": message, **extra}


def _parse_datetime(d: date, t: time) -> datetime:
    return datetime.combine(d, t)


def create_request(
    title: str,
    venue: str,
    event_date: date,
    start_time: time,
    end_time: time,
    attendees: int,
    organizer_id: int = 1,
    category: str = "workshop",
) -> dict:
    db = _session()
    try:
        venue_obj = db.query(Venue).filter(Venue.name.ilike(venue.strip())).first()
        if not venue_obj:
            return _response("error", f"Venue '{venue}' not found.")

        if venue_obj.status == VenueStatus.DISABLED:
            return _response("error", f"{venue_obj.name} is currently unavailable.")

        start_dt = _parse_datetime(event_date, start_time)
        end_dt = _parse_datetime(event_date, end_time)
        if end_dt <= start_dt:
            return _response("error", "End time must be after start time.")

        if attendees > venue_obj.capacity:
            return _response(
                "error",
                f"Attendees ({attendees}) exceed venue capacity ({venue_obj.capacity}).",
            )

        overlap = (
            db.query(Event)
            .filter(
                Event.venue_id == venue_obj.id,
                Event.status.in_(
                    [EventStatus.SUBMITTED, EventStatus.UNDER_REVIEW, EventStatus.CONFIRMED]
                ),
                Event.start_datetime < end_dt,
                Event.end_datetime > start_dt,
            )
            .first()
        )
        if overlap:
            return _response("error", "Venue already booked for that time slot.")

        try:
            cat = EventCategory(category.lower())
        except ValueError:
            cat = EventCategory.WORKSHOP

        event = Event(
            title=title,
            category=cat,
            organizer_id=organizer_id,
            venue_id=venue_obj.id,
            expected_participants=attendees,
            start_datetime=start_dt,
            end_datetime=end_dt,
            status=EventStatus.SUBMITTED,
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return _response(
            "success",
            "Request Submitted",
            request_id=event.id,
            event_status="Pending Approval",
        )
    finally:
        db.close()


def approve_request(request_id: int, reviewer_id: int = 1) -> dict:
    db = _session()
    try:
        event = db.query(Event).filter(Event.id == request_id).first()
        if not event:
            return _response("error", f"Request {request_id} not found.")
        if event.status not in (EventStatus.SUBMITTED, EventStatus.UNDER_REVIEW):
            return _response("error", f"Request {request_id} cannot be approved.")

        event.status = EventStatus.CONFIRMED
        review = Review(
            event_id=event.id,
            reviewer_id=reviewer_id,
            decision=ReviewDecision.APPROVED,
            comment="Approved via admin panel",
        )
        db.add(review)
        db.commit()
        return _response("success", f"Request {request_id} approved.")
    finally:
        db.close()


def reject_request(request_id: int, reviewer_id: int = 1, reason: str = "") -> dict:
    db = _session()
    try:
        event = db.query(Event).filter(Event.id == request_id).first()
        if not event:
            return _response("error", f"Request {request_id} not found.")
        if event.status not in (EventStatus.SUBMITTED, EventStatus.UNDER_REVIEW):
            return _response("error", f"Request {request_id} cannot be rejected.")

        event.status = EventStatus.REJECTED
        review = Review(
            event_id=event.id,
            reviewer_id=reviewer_id,
            decision=ReviewDecision.REJECTED,
            comment=reason or "Rejected via admin panel",
        )
        db.add(review)
        db.commit()
        return _response("success", f"Request {request_id} rejected.")
    finally:
        db.close()


def cancel_event(event_id: int, reason: str = "Cancelled by organizer") -> dict:
    db = _session()
    try:
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            return _response("error", f"Event {event_id} not found.")
        if event.status != EventStatus.CONFIRMED:
            return _response("error", f"Event {event_id} is not confirmed.")

        event.status = EventStatus.CANCELLED
        event.cancellation_reason = reason
        db.commit()
        return _response("success", f"Event {event_id} cancelled.")
    finally:
        db.close()


def get_pending_requests() -> list[dict]:
    db = _session()
    try:
        events = (
            db.query(Event)
            .options(joinedload(Event.venue), joinedload(Event.organizer))
            .filter(Event.status.in_([EventStatus.SUBMITTED, EventStatus.UNDER_REVIEW]))
            .order_by(Event.start_datetime)
            .all()
        )
        return [
            {
                "id": e.id,
                "title": e.title,
                "venue": e.venue.name,
                "date": e.start_datetime.strftime("%Y-%m-%d"),
                "time": f"{e.start_datetime.strftime('%I:%M %p')} – {e.end_datetime.strftime('%I:%M %p')}",
                "status": "Pending Approval",
                "attendees": e.expected_participants,
            }
            for e in events
        ]
    finally:
        db.close()


def get_confirmed_events() -> list[dict]:
    db = _session()
    try:
        events = (
            db.query(Event)
            .options(joinedload(Event.venue), joinedload(Event.organizer))
            .filter(Event.status == EventStatus.CONFIRMED)
            .order_by(Event.start_datetime)
            .all()
        )
        return [
            {
                "id": e.id,
                "event": e.title,
                "venue": e.venue.name,
                "time": f"{e.start_datetime.strftime('%b %d, %Y')} · {e.start_datetime.strftime('%I:%M %p')} – {e.end_datetime.strftime('%I:%M %p')}",
                "organizer": e.organizer.name,
            }
            for e in events
        ]
    finally:
        db.close()


def get_venue_calendar(venue_name: str | None = None, days_ahead: int = 14) -> dict:
    """Return booked slots and suggested free days for a venue."""
    db = _session()
    try:
        today = date.today()
        end = today + timedelta(days=days_ahead)

        query = db.query(Event).options(joinedload(Event.venue)).filter(
            Event.status.in_([EventStatus.SUBMITTED, EventStatus.UNDER_REVIEW, EventStatus.CONFIRMED]),
            Event.start_datetime >= datetime.combine(today, time.min),
            Event.start_datetime <= datetime.combine(end, time.max),
        )
        if venue_name:
            query = query.join(Venue).filter(Venue.name.ilike(venue_name.strip()))

        events = query.order_by(Event.start_datetime).all()

        bookings = []
        booked_dates: set[date] = set()
        for e in events:
            booked_dates.add(e.start_datetime.date())
            bookings.append(
                {
                    "venue": e.venue.name,
                    "date": e.start_datetime.strftime("%Y-%m-%d"),
                    "time": f"{e.start_datetime.strftime('%H:%M')}–{e.end_datetime.strftime('%H:%M')}",
                    "event": e.title,
                }
            )

        free_days = []
        current = today
        while current <= end:
            if current not in booked_dates:
                free_days.append(current.strftime("%Y-%m-%d (%A)"))
            current += timedelta(days=1)

        return {
            "status": "success",
            "bookings": bookings,
            "free_days": free_days[:7],
            "booked_days": sorted(d.strftime("%Y-%m-%d (%A)") for d in booked_dates),
        }
    finally:
        db.close()
