from dataclasses import dataclass, field
from datetime import datetime
from typing import List

@dataclass
class Venue:
    """Represents a bookable campus venue."""
    venue_id: str
    name: str
    venue_type: str
    capacity: int
    location: str
    amenities: str = ""
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)

    def get_amenities_list(self) -> List[str]:
        """Returns the semicolon-separated amenities as a list."""
        if not self.amenities:
            return []
        return [a.strip() for a in self.amenities.split(';') if a.strip()]
