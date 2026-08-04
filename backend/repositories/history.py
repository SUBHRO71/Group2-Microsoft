"""Append-only request and booking status history."""

from datetime import datetime

from backend.csv_store import append_row, datetime_value, next_id, read_rows


HISTORY_FIELDS = [
    "history_id",
    "request_id",
    "booking_id",
    "from_status",
    "to_status",
    "changed_by",
    "changed_at",
    "comment",
]


def load_history() -> list[dict]:
    return read_rows("status_history.csv", HISTORY_FIELDS)


def add_history(
    *,
    request_id: str | int | None = None,
    booking_id: str | int | None = None,
    from_status: str = "",
    to_status: str,
    changed_by: str | int,
    comment: str = "",
) -> dict:
    if bool(request_id) == bool(booking_id):
        raise ValueError("Exactly one of request_id or booking_id is required")
    rows = load_history()
    row = {
        "history_id": next_id(rows, "history_id"),
        "request_id": str(request_id) if request_id is not None else "",
        "booking_id": str(booking_id) if booking_id is not None else "",
        "from_status": from_status,
        "to_status": to_status,
        "changed_by": str(changed_by),
        "changed_at": datetime_value(datetime.now()),
        "comment": comment,
    }
    return append_row("status_history.csv", row, HISTORY_FIELDS)
