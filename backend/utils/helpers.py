"""
Shared utility helpers for formatting, date operations, etc.
"""
from datetime import datetime


def format_datetime(dt: datetime) -> str:
    """Format a datetime for display."""
    if dt is None:
        return ""
    return dt.strftime("%b %d, %Y %I:%M %p")


def format_date(dt: datetime) -> str:
    """Format just the date portion."""
    if dt is None:
        return ""
    return dt.strftime("%b %d, %Y")


def format_time(dt: datetime) -> str:
    """Format just the time portion."""
    if dt is None:
        return ""
    return dt.strftime("%I:%M %p")


def duration_hours(start: datetime, end: datetime) -> float:
    """Calculate duration between two datetimes in hours."""
    if not start or not end:
        return 0.0
    delta = end - start
    return round(delta.total_seconds() / 3600, 1)


STATUS_COLORS = {
    "draft": "#6B7280",
    "submitted": "#3B82F6",
    "under_review": "#F59E0B",
    "approved": "#10B981",
    "confirmed": "#059669",
    "completed": "#8B5CF6",
    "rejected": "#EF4444",
    "cancelled": "#991B1B",
}

STATUS_LABELS = {
    "draft": "Draft",
    "submitted": "Submitted",
    "under_review": "Under Review",
    "approved": "Approved",
    "confirmed": "Confirmed",
    "completed": "Completed",
    "rejected": "Rejected",
    "cancelled": "Cancelled",
}

CATEGORY_LABELS = {
    "workshop": "Workshop",
    "hackathon": "Hackathon",
    "seminar": "Seminar",
    "placement": "Placement",
    "cultural": "Cultural",
    "club_meeting": "Club Meeting",
}

CATEGORY_ICONS = {
    "workshop": "🔧",
    "hackathon": "💻",
    "seminar": "📚",
    "placement": "💼",
    "cultural": "🎭",
    "club_meeting": "👥",
}

EQUIPMENT_OPTIONS = [
    "Projector",
    "Microphone",
    "Internet",
    "Whiteboard",
    "Lab PCs",
    "Sound System",
    "Video Camera",
    "Extension Cords",
]
