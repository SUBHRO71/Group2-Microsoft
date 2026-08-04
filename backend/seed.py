"""
Seed sample data for demo / development.
"""
import json
from datetime import datetime, timedelta

from backend.database import SessionLocal, init_db
from backend.models import (
    Event,
    EventCategory,
    EventStatus,
    User,
    UserRole,
    Venue,
    VenueStatus,
    VenueType,
)


def seed_if_empty() -> None:
    init_db()
    db = SessionLocal()
    try:
        if db.query(Venue).count() > 0:
            return

        admin = User(name="Admin User", email="admin@campus.edu", role=UserRole.ADMIN)
        student = User(name="Alice Student", email="alice@campus.edu", role=UserRole.STUDENT, club_name="AI Club")
        db.add_all([admin, student])
        db.flush()

        venues = [
            Venue(name="Seminar Hall A", capacity=120, type=VenueType.SEMINAR_HALL, equipment=json.dumps(["Projector", "Microphone"])),
            Venue(name="Conference Room C", capacity=40, type=VenueType.CONFERENCE_ROOM, status=VenueStatus.DISABLED, equipment=json.dumps(["Whiteboard"])),
            Venue(name="Main Auditorium", capacity=500, type=VenueType.AUDITORIUM, equipment=json.dumps(["Projector", "Sound System"])),
            Venue(name="Computer Lab 1", capacity=60, type=VenueType.LAB, equipment=json.dumps(["Lab PCs", "Projector"])),
        ]
        db.add_all(venues)
        db.flush()

        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        events = [
            Event(
                title="Morning Seminar",
                category=EventCategory.SEMINAR,
                organizer_id=student.id,
                venue_id=venues[0].id,
                expected_participants=80,
                start_datetime=today.replace(hour=10),
                end_datetime=today.replace(hour=12),
                status=EventStatus.CONFIRMED,
            ),
            Event(
                title="AI Workshop",
                category=EventCategory.WORKSHOP,
                organizer_id=student.id,
                venue_id=venues[0].id,
                expected_participants=80,
                start_datetime=(today + timedelta(days=1)).replace(hour=14),
                end_datetime=(today + timedelta(days=1)).replace(hour=17),
                status=EventStatus.SUBMITTED,
            ),
            Event(
                title="Hackathon Prep",
                category=EventCategory.HACKATHON,
                organizer_id=student.id,
                venue_id=venues[2].id,
                expected_participants=200,
                start_datetime=(today + timedelta(days=2)).replace(hour=9),
                end_datetime=(today + timedelta(days=2)).replace(hour=18),
                status=EventStatus.SUBMITTED,
            ),
            Event(
                title="Club Meeting",
                category=EventCategory.CLUB_MEETING,
                organizer_id=student.id,
                venue_id=venues[3].id,
                expected_participants=30,
                start_datetime=today.replace(hour=18),
                end_datetime=today.replace(hour=20),
                status=EventStatus.CONFIRMED,
            ),
        ]
        db.add_all(events)
        db.commit()
    finally:
        db.close()
