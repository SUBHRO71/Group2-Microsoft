"""Booking-request CSV repository."""

from __future__ import annotations

from datetime import datetime

from backend.csv_store import append_row, datetime_value, next_id, read_rows, write_rows


REQUEST_FIELDS = [
    "request_id",
    "requester_id",
    "event_name",
    "event_type",
    "description",
    "expected_attendees",
    "start_datetime",
    "end_datetime",
    "venue_id",
    "status",
    "submitted_at",
    "reviewed_by",
    "reviewed_at",
    "review_comment",
]


def load_requests() -> list[dict]:
    return read_rows("booking_requests.csv", REQUEST_FIELDS)


def save_requests(requests: list[dict]) -> None:
    write_rows("booking_requests.csv", requests, REQUEST_FIELDS)


def add_request(request: dict) -> dict:
    requests = load_requests()
    request = dict(request)
    request.setdefault("request_id", next_id(requests, "request_id"))
    request.setdefault("status", "Pending")
    request.setdefault("submitted_at", datetime_value(datetime.now()))
    request.setdefault("reviewed_by", "")
    request.setdefault("reviewed_at", "")
    request.setdefault("review_comment", "")
    if request["status"] != "Pending":
        raise ValueError("New requests must start as Pending")
    required = ["requester_id", "event_name", "expected_attendees", "start_datetime", "end_datetime", "venue_id"]
    missing = [field for field in required if request.get(field, "") in (None, "")]
    if missing:
        raise ValueError(f"Missing request fields: {', '.join(missing)}")
    return append_row("booking_requests.csv", request, REQUEST_FIELDS)


def get_request(request_id: str | int) -> dict | None:
    value = str(request_id)
    return next((row for row in load_requests() if row.get("request_id") == value), None)


def get_all_requests() -> list[dict]:
    return load_requests()


def get_requests_by_user(user_id: str | int) -> list[dict]:
    value = str(user_id)
    return [row for row in load_requests() if row.get("requester_id") == value]


def update_request_status(
    request_id: str | int,
    status: str,
    reviewed_by: str | int | None = None,
    review_comment: str = "",
) -> dict:
    allowed = {"Pending", "Approved", "Rejected", "Cancelled"}
    if status not in allowed:
        raise ValueError(f"Invalid request status: {status}")
    requests = load_requests()
    value = str(request_id)
    for index, request in enumerate(requests):
        if request.get("request_id") == value:
            request["status"] = status
            if reviewed_by is not None:
                request["reviewed_by"] = str(reviewed_by)
                request["reviewed_at"] = datetime_value(datetime.now())
            if review_comment:
                request["review_comment"] = review_comment
            requests[index] = request
            save_requests(requests)
            return request
    raise ValueError(f"Request {request_id} not found")


def delete_request(request_id: str | int) -> dict:
    """Soft-delete a request by cancelling it while retaining its history."""
    return update_request_status(request_id, "Cancelled")
