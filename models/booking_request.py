from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from utils.constants import RequestStatus

@dataclass
class BookingRequest:
    """Represents a user event request."""
    request_id: str
    requester_id: str
    event_name: str
    event_type: str
    expected_attendees: int
    start_datetime: datetime
    end_datetime: datetime
    venue_id: str
    status: RequestStatus = RequestStatus.PENDING
    submitted_at: datetime = field(default_factory=datetime.now)
    description: str = ""
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    review_comment: str = ""
