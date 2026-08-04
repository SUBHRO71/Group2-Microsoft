from datetime import datetime

DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%S%z"

def parse_datetime(dt_str: str) -> datetime:
    """Parses a datetime string in ISO 8601 format."""
    return datetime.strptime(dt_str, DATETIME_FORMAT)

def format_datetime(dt: datetime) -> str:
    """Formats a datetime object to ISO 8601 string format."""
    return dt.strftime(DATETIME_FORMAT)
