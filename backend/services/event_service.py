"""CSV-backed event request and confirmed-booking business logic."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta

from backend.csv_store import bool_value, int_value, parse_datetime, read_rows
from backend.repositories import booking_requests, bookings, history, maintenance, venues


ACTIVE_REQUEST_STATUSES = {"Pending", "Approved"}
ACTIVE_BOOKING_STATUSES = {"Confirmed"}
BLOCKING_MAINTENANCE_STATUSES = {"Scheduled", "Active"}


def _response(status: str, message: str, **extra) -> dict:
    return {"status": status, "message": message, **extra}


def _public_id(value: str | int) -> str | int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return value


def _as_datetime(value: datetime | str) -> datetime:
    parsed = parse_datetime(value)
    if parsed is None:
        raise ValueError("A valid date and time is required")
    return parsed


def _overlaps(start_a: datetime, end_a: datetime, start_b: datetime, end_b: datetime) -> bool:
    return start_a < end_b and start_b < end_a


def _is_admin(user_id: str | int) -> bool:
    value = str(user_id)
    users = read_rows("users.csv")
    user = next((row for row in users if row.get("user_id") == value), None)
    return bool(user and user.get("role", "").strip().lower() == "admin" and bool_value(user.get("is_active"), True))


def _availability_error(venue_id: str, start: datetime, end: datetime, exclude_request_id: str | None = None) -> str | None:
    for record in maintenance.load_maintenance():
        if (
            record.get("venue_id") == venue_id
            and record.get("status") in BLOCKING_MAINTENANCE_STATUSES
            and _overlaps(start, end, _as_datetime(record["start_datetime"]), _as_datetime(record["end_datetime"]))
        ):
            return "Venue is unavailable due to maintenance."

    for request in booking_requests.load_requests():
        if (
            request.get("venue_id") == venue_id
            and request.get("request_id") != exclude_request_id
            and request.get("status") in ACTIVE_REQUEST_STATUSES
            and _overlaps(start, end, _as_datetime(request["start_datetime"]), _as_datetime(request["end_datetime"]))
        ):
            return "Venue already has an overlapping request."

    for booking in bookings.load_bookings():
        if (
            booking.get("venue_id") == venue_id
            and booking.get("status") in ACTIVE_BOOKING_STATUSES
            and _overlaps(start, end, _as_datetime(booking["start_datetime"]), _as_datetime(booking["end_datetime"]))
        ):
            return "Venue already has a confirmed booking for that time."
    return None


def create_request(
    title: str,
    venue: str,
    event_date: date,
    start_time: time,
    end_time: time,
    attendees: int,
    organizer_id: int = 2,
    category: str = "workshop",
) -> dict:
    venue_obj = venues.get_venue_by_name(venue)
    if not venue_obj:
        return _response("error", f"Venue '{venue}' not found.")
    if not bool_value(venue_obj.get("is_active"), True):
        return _response("error", f"{venue_obj['name']} is currently unavailable.")

    start_dt = datetime.combine(event_date, start_time)
    end_dt = datetime.combine(event_date, end_time)
    if end_dt <= start_dt:
        return _response("error", "End time must be after start time.")
    capacity = int_value(venue_obj.get("capacity"))
    if int(attendees) <= 0:
        return _response("error", "Attendees must be greater than zero.")
    if int(attendees) > capacity:
        return _response("error", f"Attendees ({attendees}) exceed venue capacity ({capacity}).")

    conflict = _availability_error(str(venue_obj["venue_id"]), start_dt, end_dt)
    if conflict:
        return _response("error", conflict)

    request = booking_requests.add_request(
        {
            "requester_id": str(organizer_id),
            "event_name": title.strip(),
            "event_type": category.lower(),
            "description": "",
            "expected_attendees": str(int(attendees)),
            "start_datetime": start_dt.isoformat(timespec="seconds"),
            "end_datetime": end_dt.isoformat(timespec="seconds"),
            "venue_id": str(venue_obj["venue_id"]),
        }
    )
    history.add_history(
        request_id=request["request_id"],
        to_status="Pending",
        changed_by=organizer_id,
        comment="Request submitted",
    )
    return _response(
        "success",
        "Request Submitted",
        request_id=_public_id(request["request_id"]),
        event_status="Pending Approval",
    )


def approve_request(request_id: int | str, reviewer_id: int = 1) -> dict:
    if not _is_admin(reviewer_id):
        return _response("error", "Only an Admin can approve requests.")
    request = booking_requests.get_request(request_id)
    if not request:
        return _response("error", f"Request {request_id} not found.")
    if request.get("status") != "Pending":
        return _response("error", f"Request {request_id} cannot be approved.")

    venue = venues.get_venue(request["venue_id"])
    start = _as_datetime(request["start_datetime"])
    end = _as_datetime(request["end_datetime"])
    if not venue or not bool_value(venue.get("is_active"), True):
        return _response("error", "The selected venue is inactive.")
    if int_value(request.get("expected_attendees")) > int_value(venue.get("capacity")):
        return _response("error", "Request exceeds the selected venue capacity.")
    conflict = _availability_error(str(request["venue_id"]), start, end, str(request["request_id"]))
    if conflict:
        return _response("error", conflict)

    booking = bookings.add_booking(
        {
            "request_id": request["request_id"],
            "venue_id": request["venue_id"],
            "event_name": request["event_name"],
            "expected_attendees": request["expected_attendees"],
            "start_datetime": request["start_datetime"],
            "end_datetime": request["end_datetime"],
            "confirmed_by": str(reviewer_id),
        }
    )
    booking_requests.update_request_status(
        request_id,
        "Approved",
        reviewed_by=reviewer_id,
        review_comment="Approved via admin panel",
    )
    history.add_history(
        request_id=request_id,
        from_status="Pending",
        to_status="Approved",
        changed_by=reviewer_id,
        comment="Request approved",
    )
    history.add_history(
        booking_id=booking["booking_id"],
        to_status="Confirmed",
        changed_by=reviewer_id,
        comment="Booking created from approved request",
    )
    return _response("success", f"Request {request_id} approved.")


def reject_request(request_id: int | str, reviewer_id: int = 1, reason: str = "") -> dict:
    if not _is_admin(reviewer_id):
        return _response("error", "Only an Admin can reject requests.")
    request = booking_requests.get_request(request_id)
    if not request:
        return _response("error", f"Request {request_id} not found.")
    if request.get("status") != "Pending":
        return _response("error", f"Request {request_id} cannot be rejected.")
    comment = reason.strip() or "Rejected via admin panel"
    booking_requests.update_request_status(
        request_id,
        "Rejected",
        reviewed_by=reviewer_id,
        review_comment=comment,
    )
    history.add_history(
        request_id=request_id,
        from_status="Pending",
        to_status="Rejected",
        changed_by=reviewer_id,
        comment=comment,
    )
    return _response("success", f"Request {request_id} rejected.")


def cancel_event(
    event_id: int | str,
    reason: str = "Cancelled by organizer",
    actor_id: int = 1,
) -> dict:
    booking = bookings.get_booking(event_id)
    if not booking:
        return _response("error", f"Event {event_id} not found.")
    if booking.get("status") != "Confirmed":
        return _response("error", f"Event {event_id} is not confirmed.")

    request = booking_requests.get_request(booking["request_id"])
    if not request:
        return _response("error", "The booking's original request was not found.")
    if not _is_admin(actor_id) and request.get("requester_id") != str(actor_id):
        return _response("error", "Only the requester or an Admin can cancel this booking.")

    bookings.cancel_booking(event_id, cancelled_by=actor_id, reason=reason)
    if request and request.get("status") == "Approved":
        booking_requests.update_request_status(
            booking["request_id"],
            "Cancelled",
            reviewed_by=actor_id,
            review_comment=reason,
        )
    history.add_history(
        booking_id=event_id,
        from_status="Confirmed",
        to_status="Cancelled",
        changed_by=actor_id,
        comment=reason,
    )
    if request:
        history.add_history(
            request_id=booking["request_id"],
            from_status="Approved",
            to_status="Cancelled",
            changed_by=actor_id,
            comment=reason,
        )
    return _response("success", f"Event {event_id} cancelled.")


def get_pending_requests() -> list[dict]:
    rows = []
    for request in booking_requests.load_requests():
        if request.get("status") != "Pending":
            continue
        venue = venues.get_venue(request["venue_id"])
        start = _as_datetime(request["start_datetime"])
        end = _as_datetime(request["end_datetime"])
        rows.append(
            {
                "id": _public_id(request["request_id"]),
                "title": request["event_name"],
                "venue": venue["name"] if venue else "Unknown venue",
                "date": start.strftime("%Y-%m-%d"),
                "time": f"{start.strftime('%I:%M %p')} - {end.strftime('%I:%M %p')}",
                "status": "Pending Approval",
                "attendees": int_value(request.get("expected_attendees")),
            }
        )
    return sorted(rows, key=lambda row: (row["date"], row["time"]))


def get_confirmed_events() -> list[dict]:
    users = {row.get("user_id"): row for row in read_rows("users.csv")}
    rows = []
    for booking in bookings.load_bookings():
        if booking.get("status") != "Confirmed":
            continue
        venue = venues.get_venue(booking["venue_id"])
        request = booking_requests.get_request(booking["request_id"])
        organizer = users.get(request.get("requester_id")) if request else None
        start = _as_datetime(booking["start_datetime"])
        end = _as_datetime(booking["end_datetime"])
        rows.append(
            {
                "id": _public_id(booking["booking_id"]),
                "event": booking["event_name"],
                "venue": venue["name"] if venue else "Unknown venue",
                "time": f"{start.strftime('%b %d, %Y')} · {start.strftime('%I:%M %p')} - {end.strftime('%I:%M %p')}",
                "organizer": organizer.get("full_name", "Unknown") if organizer else "Unknown",
            }
        )
    return sorted(rows, key=lambda row: row["time"])


def get_venue_calendar(venue_name: str | None = None, days_ahead: int = 14) -> dict:
    today = date.today()
    end_date = today + timedelta(days=days_ahead)
    selected_venue = venues.get_venue_by_name(venue_name) if venue_name else None
    rows = []
    booked_dates: set[date] = set()
    for booking in bookings.load_bookings():
        if booking.get("status") != "Confirmed":
            continue
        venue = venues.get_venue(booking["venue_id"])
        start = _as_datetime(booking["start_datetime"])
        if selected_venue and booking.get("venue_id") != selected_venue.get("venue_id"):
            continue
        if start.date() < today or start.date() > end_date:
            continue
        booked_dates.add(start.date())
        rows.append(
            {
                "venue": venue["name"] if venue else "Unknown venue",
                "date": start.strftime("%Y-%m-%d"),
                "time": f"{start.strftime('%H:%M')} - {_as_datetime(booking['end_datetime']).strftime('%H:%M')}",
                "event": booking["event_name"],
            }
        )

    free_days = []
    current = today
    while current <= end_date:
        if current not in booked_dates:
            free_days.append(current.strftime("%Y-%m-%d (%A)"))
        current += timedelta(days=1)
    return {
        "status": "success",
        "bookings": sorted(rows, key=lambda row: (row["date"], row["time"])),
        "free_days": free_days[:7],
        "booked_days": sorted(day.strftime("%Y-%m-%d (%A)") for day in booked_dates),
    }


def get_venue_schedule_today() -> list[dict]:
    today = date.today()
    rows = []
    for booking in bookings.load_bookings():
        if booking.get("status") != "Confirmed":
            continue
        start = _as_datetime(booking["start_datetime"])
        if start.date() != today:
            continue
        venue = venues.get_venue(booking["venue_id"])
        end = _as_datetime(booking["end_datetime"])
        rows.append(
            {
                "Venue": venue["name"] if venue else "Unknown venue",
                "Time": f"{start.strftime('%H:%M')} - {end.strftime('%H:%M')}",
                "Event": booking["event_name"],
                "Status": booking["status"],
            }
        )
    return sorted(rows, key=lambda row: (row["Venue"], row["Time"]))
