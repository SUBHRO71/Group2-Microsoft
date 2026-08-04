"""
Thin router — Streamlit calls these functions only.
Delegates all business logic to backend services.
"""
from datetime import date, time

from backend.services import analytics_service, event_service, venue_service


def create_request(
    title: str,
    venue: str,
    event_date: date,
    start_time: time,
    end_time: time,
    attendees: int,
    organizer_id: int = 1,
) -> dict:
    return event_service.create_request(
        title=title,
        venue=venue,
        event_date=event_date,
        start_time=start_time,
        end_time=end_time,
        attendees=attendees,
        organizer_id=organizer_id,
    )


def approve_request(request_id: int, reviewer_id: int = 1) -> dict:
    return event_service.approve_request(request_id, reviewer_id)


def reject_request(request_id: int, reviewer_id: int = 1, reason: str = "") -> dict:
    return event_service.reject_request(request_id, reviewer_id, reason)


def cancel_event(event_id: int, reason: str = "Cancelled by user", actor_id: int = 1) -> dict:
    return event_service.cancel_event(event_id, reason, actor_id)


def get_pending_requests() -> list[dict]:
    return event_service.get_pending_requests()


def get_confirmed_events() -> list[dict]:
    return event_service.get_confirmed_events()


def get_venues() -> list[dict]:
    return venue_service.get_venues()


def get_venues_status() -> list[dict]:
    return venue_service.get_venues_status()


def get_dashboard_stats() -> dict:
    return analytics_service.get_dashboard_stats()


def get_venue_calendar(venue_name: str | None = None) -> dict:
    return event_service.get_venue_calendar(venue_name)


def get_venue_schedule_today() -> list[dict]:
    return venue_service.get_venue_schedule_today()
