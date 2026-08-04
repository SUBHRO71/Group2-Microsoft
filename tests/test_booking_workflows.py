import pytest
from datetime import datetime
from typing import Optional

from models.booking_request import BookingRequest
from models.booking import Booking
from models.status_history import StatusHistory
from utils.constants import RequestStatus, BookingStatus
from storage.booking_interface import BookingInterface
from backend.booking_service import submit_request, approve_request, reject_request, cancel_booking
from tests.test_validation_venues import MockVenueStorage

class MockBookingStorage(BookingInterface):
    def __init__(self):
        self.requests = {}
        self.bookings = {}
        self.history = []
        self.overlap_count = 0
        
    def save_booking_request(self, request: BookingRequest) -> None:
        self.requests[request.request_id] = request

    def get_booking_request(self, request_id: str) -> Optional[BookingRequest]:
        return self.requests.get(request_id)

    def update_booking_request(self, request: BookingRequest) -> None:
        self.requests[request.request_id] = request

    def save_booking(self, booking: Booking) -> None:
        self.bookings[booking.booking_id] = booking

    def get_booking(self, booking_id: str) -> Optional[Booking]:
        return self.bookings.get(booking_id)

    def update_booking(self, booking: Booking) -> None:
        self.bookings[booking.booking_id] = booking

    def get_overlapping_count(self, venue_id: str, start_time: datetime, end_time: datetime) -> int:
        return self.overlap_count

    def save_history(self, history: StatusHistory) -> None:
        self.history.append(history)

    def get_all_stats(self) -> dict:
        return {"pending": len(self.requests)}

def test_submit_request():
    v_storage = MockVenueStorage()
    b_storage = MockBookingStorage()
    
    start = datetime(2026, 8, 5, 10, 0)
    end = datetime(2026, 8, 5, 12, 0)
    
    req = submit_request("U1", "Test", "Type", 50, start, end, "V1", "Desc", v_storage, b_storage)
    
    assert req.status == RequestStatus.PENDING
    assert req.request_id in b_storage.requests
    assert len(b_storage.history) == 1
    assert b_storage.history[0].request_id == req.request_id
    assert b_storage.history[0].to_status == RequestStatus.PENDING.value

def test_approve_request():
    v_storage = MockVenueStorage()
    b_storage = MockBookingStorage()
    
    # Create manual pending request
    req = BookingRequest(
        request_id="R1", requester_id="U1", event_name="T", event_type="T", 
        expected_attendees=50, start_datetime=datetime(2026,8,5,10,0), 
        end_datetime=datetime(2026,8,5,12,0), venue_id="V1"
    )
    b_storage.save_booking_request(req)
    
    booking = approve_request("R1", "A1", v_storage, b_storage)
    
    assert booking.status == BookingStatus.CONFIRMED
    assert req.status == RequestStatus.APPROVED
    assert len(b_storage.history) == 2
    assert b_storage.history[0].request_id == "R1"
    assert b_storage.history[1].booking_id == booking.booking_id

def test_reject_request():
    b_storage = MockBookingStorage()
    req = BookingRequest(
        request_id="R2", requester_id="U1", event_name="T", event_type="T", 
        expected_attendees=50, start_datetime=datetime.now(), end_datetime=datetime.now(), venue_id="V1"
    )
    b_storage.save_booking_request(req)
    
    reject_request("R2", "A1", "No space", b_storage)
    assert req.status == RequestStatus.REJECTED
    assert len(b_storage.history) == 1

def test_cancel_booking():
    b_storage = MockBookingStorage()
    booking = Booking(
        booking_id="B1", request_id="R1", venue_id="V1", event_name="T",
        expected_attendees=50, start_datetime=datetime.now(), end_datetime=datetime.now(), confirmed_by="A1"
    )
    b_storage.save_booking(booking)
    
    cancel_booking("B1", "U1", "Changed plans", b_storage)
    assert booking.status == BookingStatus.CANCELLED
    assert len(b_storage.history) == 1
