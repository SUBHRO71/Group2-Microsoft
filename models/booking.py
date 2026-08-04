from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from utils.constants import BookingStatus

@dataclass
class Booking:
    """Stores confirmed bookings created after approval."""
    booking_id: str
    request_id: str
    venue_id: str
    event_name: str
    expected_attendees: int
    start_datetime: datetime
    end_datetime: datetime
    confirmed_by: str
    status: BookingStatus = BookingStatus.CONFIRMED
    confirmed_at: datetime = field(default_factory=datetime.now)
    cancelled_by: Optional[str] = None
    cancelled_at: Optional[datetime] = None
    cancellation_reason: str = ""
