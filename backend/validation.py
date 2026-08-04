from datetime import datetime
from storage.venue_interface import VenueInterface
from models.venue import Venue

class ValidationError(Exception):
    """Base class for validation exceptions."""
    pass

class CapacityError(ValidationError):
    """Raised when expected attendees exceed venue capacity."""
    pass

class ConflictError(ValidationError):
    """Raised when there is a booking conflict or maintenance block."""
    pass

def validate_time(start_datetime: datetime, end_datetime: datetime) -> None:
    """
    Validates that the start time is strictly before the end time.
    Raises ValueError if invalid.
    """
    if start_datetime >= end_datetime:
        raise ValueError("Start time must be strictly before end time.")

def venue_exists(venue_id: str, storage: VenueInterface) -> Venue:
    """
    Checks if the venue exists and is active.
    Returns the Venue object if valid.
    Raises ValueError if venue is not found or inactive.
    """
    venue = storage.get_venue(venue_id)
    if not venue:
        raise ValueError(f"Venue with ID '{venue_id}' does not exist.")
    if not venue.is_active:
        raise ValueError(f"Venue '{venue.name}' is currently inactive.")
    return venue

def check_capacity(venue: Venue, expected_attendees: int) -> None:
    """
    Compares the venue capacity against expected participants.
    Raises CapacityError if attendees exceed capacity.
    """
    if expected_attendees <= 0:
        raise ValueError("Expected attendees must be greater than 0.")
    if expected_attendees > venue.capacity:
        raise CapacityError(f"Expected attendees ({expected_attendees}) exceeds venue capacity ({venue.capacity}).")

def check_maintenance(venue_id: str, start_datetime: datetime, end_datetime: datetime, storage: VenueInterface) -> None:
    """
    Checks if the venue is under maintenance during the requested time.
    Raises ConflictError if blocked by maintenance.
    """
    blocks = storage.get_maintenance_blocks(venue_id, start_datetime, end_datetime)
    active_blocks = [block for block in blocks if block.blocks_booking()]
    if active_blocks:
        reason = active_blocks[0].reason
        raise ConflictError(f"Venue is blocked for maintenance/renovation during this time. Reason: {reason}")

def check_booking_conflict(overlapping_count: int) -> None:
    """
    Checks for conflicts with confirmed events or pending requests.
    The caller is responsible for querying the storage and providing the count.
    Raises ConflictError if overlapping_count > 0.
    """
    if overlapping_count > 0:
        raise ConflictError("Venue is already committed to overlapping pending requests or confirmed bookings.")
