from datetime import datetime
from typing import List, Protocol
from storage.venue_interface import VenueInterface
from models.venue import Venue
from backend.validation import (
    check_capacity, 
    check_maintenance, 
    check_booking_conflict, 
    validate_time, 
    ConflictError, 
    CapacityError
)

class BookingConflictChecker(Protocol):
    """Protocol for checking overlapping bookings/requests without importing Person B's domain."""
    def get_overlapping_count(self, venue_id: str, start: datetime, end: datetime) -> int:
        pass

def get_available_venues(
    start_datetime: datetime, 
    end_datetime: datetime, 
    expected_attendees: int, 
    venue_storage: VenueInterface,
    conflict_checker: BookingConflictChecker
) -> List[Venue]:
    """
    Returns all venues that satisfy:
    - active status
    - capacity >= expected_attendees
    - no maintenance blocks overlapping the requested time
    - no overlapping confirmed bookings or pending requests
    """
    validate_time(start_datetime, end_datetime)
    
    all_venues = venue_storage.get_all_venues()
    available_venues = []
    
    for venue in all_venues:
        if not venue.is_active:
            continue
            
        try:
            check_capacity(venue, expected_attendees)
            check_maintenance(venue.venue_id, start_datetime, end_datetime, venue_storage)
            
            overlap_count = conflict_checker.get_overlapping_count(venue.venue_id, start_datetime, end_datetime)
            check_booking_conflict(overlap_count)
            
            available_venues.append(venue)
        except (CapacityError, ConflictError):
            # Venue does not satisfy requirements
            continue
            
    return available_venues

def get_venue_status(
    venue_id: str, 
    time: datetime, 
    venue_storage: VenueInterface,
    conflict_checker: BookingConflictChecker
) -> str:
    """
    Returns the status of the venue at a specific point in time.
    Returns: 'Available', 'Occupied', 'Under Maintenance', or 'Unavailable'.
    """
    venue = venue_storage.get_venue(venue_id)
    if not venue or not venue.is_active:
        return 'Unavailable'
        
    try:
        check_maintenance(venue_id, time, time, venue_storage)
    except ConflictError:
        return 'Under Maintenance'
        
    overlap_count = conflict_checker.get_overlapping_count(venue_id, time, time)
    if overlap_count > 0:
        return 'Occupied'
        
    return 'Available'
