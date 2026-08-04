from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class StatusHistory:
    """Provides an audit trail for request approvals, rejections, and booking cancellations."""
    history_id: str
    to_status: str
    changed_by: str
    request_id: Optional[str] = None
    booking_id: Optional[str] = None
    from_status: str = ""
    changed_at: datetime = field(default_factory=datetime.now)
    comment: str = ""
