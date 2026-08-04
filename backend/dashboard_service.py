from storage.booking_interface import BookingInterface

def dashboard_stats(booking_storage: BookingInterface) -> dict:
    """Returns system-wide statistics like pending, approved, and cancelled counts."""
    return booking_storage.get_all_stats()
