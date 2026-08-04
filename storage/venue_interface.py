from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from models.venue import Venue
from models.maintenance import Maintenance

class VenueInterface(ABC):
    """Abstract interface for venue data access."""

    @abstractmethod
    def get_venue(self, venue_id: str) -> Optional[Venue]:
        """Retrieve a venue by its ID."""
        pass

    @abstractmethod
    def get_all_venues(self) -> List[Venue]:
        """Retrieve all venues."""
        pass

    @abstractmethod
    def get_maintenance_blocks(self, venue_id: str, start_time: datetime, end_time: datetime) -> List[Maintenance]:
        """
        Retrieve all maintenance blocks for a given venue that overlap with the provided time range.
        A maintenance block overlaps if its start is before the requested end AND its end is after the requested start.
        """
        pass
