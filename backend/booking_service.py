import uuid
from datetime import datetime
from models.booking_request import BookingRequest
from models.booking import Booking
from models.status_history import StatusHistory
from storage.booking_interface import BookingInterface
from storage.venue_interface import VenueInterface
from utils.constants import RequestStatus, BookingStatus
from backend.validation import (
    validate_time, venue_exists, check_capacity, check_maintenance, check_booking_conflict
)

def submit_request(
    requester_id: str,
    event_name: str,
    event_type: str,
    expected_attendees: int,
    start_datetime: datetime,
    end_datetime: datetime,
    venue_id: str,
    description: str,
    venue_storage: VenueInterface,
    booking_storage: BookingInterface
) -> BookingRequest:
    """Submits a new booking request after validating all business rules."""
    # 1. Validation
    validate_time(start_datetime, end_datetime)
    venue = venue_exists(venue_id, venue_storage)
    check_capacity(venue, expected_attendees)
    check_maintenance(venue_id, start_datetime, end_datetime, venue_storage)
    
    overlap_count = booking_storage.get_overlapping_count(venue_id, start_datetime, end_datetime)
    check_booking_conflict(overlap_count)

    # 2. Create Request
    request_id = f"R_{uuid.uuid4().hex[:6].upper()}"
    request = BookingRequest(
        request_id=request_id,
        requester_id=requester_id,
        event_name=event_name,
        event_type=event_type,
        expected_attendees=expected_attendees,
        start_datetime=start_datetime,
        end_datetime=end_datetime,
        venue_id=venue_id,
        description=description,
        status=RequestStatus.PENDING
    )
    booking_storage.save_booking_request(request)

    # 3. Save History
    history = StatusHistory(
        history_id=f"H_{uuid.uuid4().hex[:6].upper()}",
        request_id=request_id,
        to_status=RequestStatus.PENDING.value,
        changed_by=requester_id,
        comment="Request submitted"
    )
    booking_storage.save_history(history)

    return request

def approve_request(
    request_id: str,
    admin_id: str,
    venue_storage: VenueInterface,
    booking_storage: BookingInterface
) -> Booking:
    """Approves a request and creates an immutable Booking snapshot."""
    request = booking_storage.get_booking_request(request_id)
    if not request:
        raise ValueError("Request not found.")
    if request.status != RequestStatus.PENDING:
        raise ValueError("Only pending requests can be approved.")

    # Re-validate maintenance before approval just in case
    check_maintenance(request.venue_id, request.start_datetime, request.end_datetime, venue_storage)

    # Update Request
    request.status = RequestStatus.APPROVED
    request.reviewed_by = admin_id
    request.reviewed_at = datetime.now()
    request.review_comment = "Approved"
    booking_storage.update_booking_request(request)

    # Create Booking
    booking_id = f"B_{uuid.uuid4().hex[:6].upper()}"
    booking = Booking(
        booking_id=booking_id,
        request_id=request_id,
        venue_id=request.venue_id,
        event_name=request.event_name,
        expected_attendees=request.expected_attendees,
        start_datetime=request.start_datetime,
        end_datetime=request.end_datetime,
        confirmed_by=admin_id
    )
    booking_storage.save_booking(booking)

    # Audit Trail
    booking_storage.save_history(StatusHistory(
        history_id=f"H_{uuid.uuid4().hex[:6].upper()}",
        request_id=request_id,
        from_status=RequestStatus.PENDING.value,
        to_status=RequestStatus.APPROVED.value,
        changed_by=admin_id,
        comment="Request approved"
    ))
    
    booking_storage.save_history(StatusHistory(
        history_id=f"H_{uuid.uuid4().hex[:6].upper()}",
        booking_id=booking_id,
        to_status=BookingStatus.CONFIRMED.value,
        changed_by=admin_id,
        comment="Booking created"
    ))

    return booking

def reject_request(request_id: str, admin_id: str, comment: str, booking_storage: BookingInterface) -> None:
    """Rejects a request and frees up the venue."""
    request = booking_storage.get_booking_request(request_id)
    if not request or request.status != RequestStatus.PENDING:
        raise ValueError("Only pending requests can be rejected.")

    request.status = RequestStatus.REJECTED
    request.reviewed_by = admin_id
    request.reviewed_at = datetime.now()
    request.review_comment = comment
    booking_storage.update_booking_request(request)

    booking_storage.save_history(StatusHistory(
        history_id=f"H_{uuid.uuid4().hex[:6].upper()}",
        request_id=request_id,
        from_status=RequestStatus.PENDING.value,
        to_status=RequestStatus.REJECTED.value,
        changed_by=admin_id,
        comment=comment
    ))

def cancel_booking(booking_id: str, user_id: str, reason: str, booking_storage: BookingInterface) -> None:
    """Cancels a confirmed booking and frees up the venue."""
    booking = booking_storage.get_booking(booking_id)
    if not booking or booking.status != BookingStatus.CONFIRMED:
        raise ValueError("Only confirmed bookings can be cancelled.")

    booking.status = BookingStatus.CANCELLED
    booking.cancelled_by = user_id
    booking.cancelled_at = datetime.now()
    booking.cancellation_reason = reason
    booking_storage.update_booking(booking)

    booking_storage.save_history(StatusHistory(
        history_id=f"H_{uuid.uuid4().hex[:6].upper()}",
        booking_id=booking_id,
        from_status=BookingStatus.CONFIRMED.value,
        to_status=BookingStatus.CANCELLED.value,
        changed_by=user_id,
        comment=reason
    ))
