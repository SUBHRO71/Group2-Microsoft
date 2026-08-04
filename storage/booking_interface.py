from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from models.booking_request import BookingRequest
from models.booking import Booking
from models.status_history import StatusHistory

class BookingInterface(ABC):
    """Abstract interface for booking and request data access."""

    @abstractmethod
    def save_booking_request(self, request: BookingRequest) -> None:
        pass

    @abstractmethod
    def get_booking_request(self, request_id: str) -> Optional[BookingRequest]:
        pass

    @abstractmethod
    def update_booking_request(self, request: BookingRequest) -> None:
        pass

    @abstractmethod
    def save_booking(self, booking: Booking) -> None:
        pass

    @abstractmethod
    def get_booking(self, booking_id: str) -> Optional[Booking]:
        pass

    @abstractmethod
    def update_booking(self, booking: Booking) -> None:
        pass

    @abstractmethod
    def get_overlapping_count(self, venue_id: str, start_time: datetime, end_time: datetime) -> int:
        """
        Returns the number of Confirmed Bookings OR Pending Requests 
        that overlap with the given time block for a specific venue.
        """
        pass

    @abstractmethod
    def save_history(self, history: StatusHistory) -> None:
        pass

    @abstractmethod
    def get_all_stats(self) -> dict:
        """Returns statistics like pending, approved, cancelled counts."""
        pass
