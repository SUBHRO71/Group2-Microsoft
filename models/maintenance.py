from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

class MaintenanceStatus(str, Enum):
    SCHEDULED = "Scheduled"
    ACTIVE = "Active"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"

@dataclass
class Maintenance:
    """Represents a venue maintenance block."""
    maintenance_id: str
    venue_id: str
    start_datetime: datetime
    end_datetime: datetime
    reason: str
    status: MaintenanceStatus = MaintenanceStatus.SCHEDULED
    created_by: str = ""
    created_at: datetime = field(default_factory=datetime.now)

    def blocks_booking(self) -> bool:
        """A maintenance record blocks booking when its status is Scheduled or Active."""
        return self.status in (MaintenanceStatus.SCHEDULED, MaintenanceStatus.ACTIVE)
