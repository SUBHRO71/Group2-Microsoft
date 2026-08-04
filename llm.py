"""
LLM intent extraction and function routing.
Streamlit chat calls handle_chat() — no business logic here, only routing.
"""
import re
from datetime import date, time, timedelta

import router


def handle_chat(user_message: str) -> dict:
    """
    Process a natural-language message, route to backend functions,
    and return a user-facing response dict:
      {"status": "success"|"error", "message": str, "data": optional}
    """
    msg = user_message.strip()
    lower = msg.lower()

    if _is_availability_query(lower):
        return _handle_availability(msg, lower)

    if _is_booking_query(lower):
        return _handle_booking(msg, lower)

    if _is_pending_query(lower):
        return _handle_pending_list()

    if _is_confirmed_query(lower):
        return _handle_confirmed_list()

    return {
        "status": "success",
        "message": (
            "I can help you **book a venue**, **check availability**, or "
            "**view pending/confirmed events**.\n\n"
            "Try:\n"
            "- *Book Seminar Hall A for an AI Workshop tomorrow from 2 PM to 5 PM for 80 students.*\n"
            "- *Show availability for Main Auditorium*\n"
            "- *What events are pending approval?*"
        ),
    }


# ── Intent detection ────────────────────────────────────────────────────────


def _is_availability_query(lower: str) -> bool:
    keywords = ("available", "availability", "free", "calendar", "booked", "schedule")
    return any(k in lower for k in keywords)


def _is_booking_query(lower: str) -> bool:
    keywords = ("book", "reserve", "schedule", "request", "organize", "host")
    return any(k in lower for k in keywords) and not _is_availability_query(lower)


def _is_pending_query(lower: str) -> bool:
    return "pending" in lower or "awaiting approval" in lower


def _is_confirmed_query(lower: str) -> bool:
    return "confirmed" in lower or "upcoming event" in lower


# ── Handlers ────────────────────────────────────────────────────────────────


def _handle_availability(msg: str, lower: str) -> dict:
    venue_name = _extract_venue(msg)
    cal = router.get_venue_calendar(venue_name)

    lines = ["📅 **Venue Availability**"]
    if venue_name:
        lines.append(f"\n**{venue_name}**")
    else:
        lines.append("\n_All venues (next 14 days)_")

    if cal["bookings"]:
        lines.append("\n**Booked slots:**")
        for b in cal["bookings"]:
            lines.append(f"- {b['date']} · {b['time']} — {b['event']} ({b['venue']})")
    else:
        lines.append("\n_No bookings found in the next 14 days._")

    if cal["booked_days"]:
        lines.append("\n**Days with bookings:**")
        for d in cal["booked_days"]:
            lines.append(f"- 🔴 {d}")

    if cal["free_days"]:
        lines.append("\n**Suggested free days:**")
        for d in cal["free_days"]:
            lines.append(f"- 🟢 {d}")

    return {"status": "success", "message": "\n".join(lines), "data": cal}


def _handle_booking(msg: str, lower: str) -> dict:
    venue = _extract_venue(msg)
    title = _extract_title(msg)
    event_date = _extract_date(lower)
    start_t, end_t = _extract_time_range(lower)
    attendees = _extract_attendees(lower)

    if not venue:
        venues = router.get_venues()
        names = ", ".join(v["name"] for v in venues)
        return {
            "status": "error",
            "message": f"Which venue would you like? Available: {names}",
        }

    if not start_t or not end_t:
        return {
            "status": "error",
            "message": "Please include a start and end time (e.g. *from 2 PM to 5 PM*).",
        }

    result = router.create_request(
        title=title,
        venue=venue,
        event_date=event_date,
        start_time=start_t,
        end_time=end_t,
        attendees=attendees,
    )

    if result["status"] == "success":
        result["message"] = (
            "✅ **Request Created Successfully**\n\n"
            f"**Status:** {result.get('event_status', 'Pending Approval')}\n"
            f"**Request ID:** {result.get('request_id')}\n"
            f"**Venue:** {venue}\n"
            f"**Date:** {event_date.strftime('%b %d, %Y')}\n"
            f"**Time:** {start_t.strftime('%I:%M %p')} – {end_t.strftime('%I:%M %p')}\n"
            f"**Attendees:** {attendees}"
        )
    return result


def _handle_pending_list() -> dict:
    pending = router.get_pending_requests()
    if not pending:
        return {"status": "success", "message": "No pending requests right now."}

    lines = ["📋 **Pending Requests**\n"]
    for p in pending:
        lines.append(
            f"- **#{p['id']}** {p['title']} · {p['venue']} · {p['date']} · {p['time']}"
        )
    return {"status": "success", "message": "\n".join(lines)}


def _handle_confirmed_list() -> dict:
    events = router.get_confirmed_events()
    if not events:
        return {"status": "success", "message": "No confirmed events scheduled."}

    lines = ["✅ **Confirmed Events**\n"]
    for e in events:
        lines.append(f"- **{e['event']}** · {e['venue']} · {e['time']} · {e['organizer']}")
    return {"status": "success", "message": "\n".join(lines)}


# ── Extraction helpers ──────────────────────────────────────────────────────


def _extract_venue(msg: str) -> str | None:
    venues = router.get_venues()
    msg_lower = msg.lower()
    for v in venues:
        if v["name"].lower() in msg_lower:
            return v["name"]
    return None


def _extract_title(msg: str) -> str:
    patterns = [
        r"(?:for\s+(?:an?\s+)?)([\w\s]+?)(?:\s+(?:tomorrow|today|on\s+\w+|from\s+\d|for\s+\d))",
        r"(?:book|reserve|schedule)\s+(?:[\w\s]+?\s+for\s+)([\w\s]+?)(?:\s+(?:tomorrow|today|from))",
    ]
    for pat in patterns:
        m = re.search(pat, msg, re.IGNORECASE)
        if m:
            title = m.group(1).strip()
            title = re.sub(r"^(seminar hall \w+|conference room \w+|main auditorium|computer lab \d+)\s+for\s+", "", title, flags=re.IGNORECASE)
            if title and len(title) > 2:
                return title.title()
    return "Campus Event"


def _extract_date(lower: str) -> date:
    if "tomorrow" in lower:
        return date.today() + timedelta(days=1)
    if "today" in lower:
        return date.today()
    day_match = re.search(
        r"(monday|tuesday|wednesday|thursday|friday|saturday|sunday)",
        lower,
    )
    if day_match:
        target = day_match.group(1)
        today = date.today()
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        target_idx = days.index(target)
        today_idx = today.weekday()
        delta = (target_idx - today_idx) % 7
        if delta == 0:
            delta = 7
        return today + timedelta(days=delta)
    return date.today() + timedelta(days=1)


def _extract_time_range(lower: str) -> tuple[time | None, time | None]:
    pattern = r"from\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\s+to\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?"
    m = re.search(pattern, lower)
    if not m:
        pattern2 = r"(\d{1,2})\s*(am|pm)\s+to\s+(\d{1,2})\s*(am|pm)"
        m2 = re.search(pattern2, lower)
        if m2:
            start = _to_time(int(m2.group(1)), 0, m2.group(2))
            end = _to_time(int(m2.group(3)), 0, m2.group(4))
            return start, end
        return None, None

    start = _to_time(int(m.group(1)), int(m.group(2) or 0), m.group(3))
    end = _to_time(int(m.group(4)), int(m.group(5) or 0), m.group(6))
    return start, end


def _to_time(hour: int, minute: int, meridiem: str | None) -> time:
    if meridiem:
        if meridiem.lower() == "pm" and hour != 12:
            hour += 12
        elif meridiem.lower() == "am" and hour == 12:
            hour = 0
    return time(hour, minute)


def _extract_attendees(lower: str) -> int:
    m = re.search(r"(\d+)\s*(?:students|people|attendees|participants)", lower)
    if m:
        return int(m.group(1))
    m2 = re.search(r"for\s+(\d+)", lower)
    if m2:
        return int(m2.group(1))
    return 50
