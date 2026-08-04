import pytest
from datetime import datetime
from typing import List, Optional

from models.venue import Venue
from models.maintenance import Maintenance, MaintenanceStatus
from storage.venue_interface import VenueInterface
from backend.validation import (
    validate_time, venue_exists, check_capacity, check_maintenance, check_booking_conflict,
    CapacityError, ConflictError
)
from backend.venue_service import get_available_venues, get_venue_status, BookingConflictChecker

class MockVenueStorage(VenueInterface):
    def __init__(self):
        self.venues = {
            "V1": Venue(venue_id="V1", name="Hall A", venue_type="Hall", capacity=100, location="Loc1", is_active=True),
            "V2": Venue(venue_id="V2", name="Hall B", venue_type="Hall", capacity=50, location="Loc2", is_active=True),
            "V3": Venue(venue_id="V3", name="Hall C", venue_type="Hall", capacity=200, location="Loc3", is_active=False)
        }
        self.maintenance_blocks = [
            Maintenance(
                maintenance_id="M1",
                venue_id="V1",
                start_datetime=datetime(2026, 8, 4, 10, 0),
                end_datetime=datetime(2026, 8, 4, 12, 0),
                reason="Renovation",
                status=MaintenanceStatus.SCHEDULED
            )
        ]

    def get_venue(self, venue_id: str) -> Optional[Venue]:
        return self.venues.get(venue_id)

    def get_all_venues(self) -> List[Venue]:
        return list(self.venues.values())

    def get_maintenance_blocks(self, venue_id: str, start_time: datetime, end_time: datetime) -> List[Maintenance]:
        blocks = []
        for b in self.maintenance_blocks:
            if b.venue_id == venue_id:
                if b.start_datetime < end_time and b.end_datetime > start_time:
                    blocks.append(b)
        return blocks

class MockConflictChecker(BookingConflictChecker):
    def __init__(self):
        self.count = 0

    def get_overlapping_count(self, venue_id: str, start: datetime, end: datetime) -> int:
        return self.count

def test_validate_time():
    start = datetime(2026, 8, 4, 10, 0)
    end = datetime(2026, 8, 4, 12, 0)
    validate_time(start, end)
    
    with pytest.raises(ValueError):
        validate_time(end, start)

def test_venue_exists():
    storage = MockVenueStorage()
    venue = venue_exists("V1", storage)
    assert venue.name == "Hall A"
    
    with pytest.raises(ValueError):
        venue_exists("V3", storage) # inactive
        
    with pytest.raises(ValueError):
        venue_exists("INVALID", storage)

def test_check_capacity():
    storage = MockVenueStorage()
    venue = storage.get_venue("V1")
    
    check_capacity(venue, 100) # should pass
    check_capacity(venue, 1) # should pass
    
    with pytest.raises(CapacityError):
        check_capacity(venue, 101)
        
    with pytest.raises(ValueError):
        check_capacity(venue, 0)

def test_check_maintenance():
    storage = MockVenueStorage()
    
    # Overlapping time
    with pytest.raises(ConflictError):
        check_maintenance("V1", datetime(2026, 8, 4, 11, 0), datetime(2026, 8, 4, 13, 0), storage)
        
    # Non-overlapping time
    check_maintenance("V1", datetime(2026, 8, 4, 13, 0), datetime(2026, 8, 4, 14, 0), storage)

def test_check_booking_conflict():
    check_booking_conflict(0) # should pass
    
    with pytest.raises(ConflictError):
        check_booking_conflict(1)

def test_get_available_venues():
    storage = MockVenueStorage()
    checker = MockConflictChecker()
    
    start = datetime(2026, 8, 4, 14, 0)
    end = datetime(2026, 8, 4, 16, 0)
    
    # Need capacity 100, no conflicts, active venue
    venues = get_available_venues(start, end, 100, storage, checker)
    assert len(venues) == 1
    assert venues[0].venue_id == "V1"
    
    # Block V1 with booking conflict
    checker.count = 1
    venues = get_available_venues(start, end, 100, storage, checker)
    assert len(venues) == 0

def test_get_venue_status():
    storage = MockVenueStorage()
    checker = MockConflictChecker()
    
    # Check maintenance
    t = datetime(2026, 8, 4, 11, 0)
    assert get_venue_status("V1", t, storage, checker) == "Under Maintenance"
    
    # Check occupied
    t = datetime(2026, 8, 4, 14, 0)
    checker.count = 1
    assert get_venue_status("V1", t, storage, checker) == "Occupied"
    
    # Check available
    checker.count = 0
    assert get_venue_status("V1", t, storage, checker) == "Available"
    
    # Check unavailable (inactive or not exists)
    assert get_venue_status("V3", t, storage, checker) == "Unavailable"
