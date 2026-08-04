"""
SQLAlchemy ORM models for the Campus Event Management System.
"""
import enum
import json
from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Enum as SAEnum,
)
from sqlalchemy.orm import relationship

from backend.database import Base


# ── Enumerations ──────────────────────────────────────────────────────────────

class UserRole(str, enum.Enum):
    STUDENT = "student"
    FACULTY = "faculty"
    ADMIN = "admin"
    SECURITY = "security"


class VenueType(str, enum.Enum):
    AUDITORIUM = "auditorium"
    SEMINAR_HALL = "seminar_hall"
    LAB = "lab"
    CONFERENCE_ROOM = "conference_room"
    OPEN_AREA = "open_area"


class VenueStatus(str, enum.Enum):
    ACTIVE = "active"
    DISABLED = "disabled"


class EventCategory(str, enum.Enum):
    WORKSHOP = "workshop"
    HACKATHON = "hackathon"
    SEMINAR = "seminar"
    PLACEMENT = "placement"
    CULTURAL = "cultural"
    CLUB_MEETING = "club_meeting"


class EventStatus(str, enum.Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class ReviewDecision(str, enum.Enum):
    APPROVED = "approved"
    REJECTED = "rejected"


# ── Models ────────────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    role = Column(SAEnum(UserRole), nullable=False, default=UserRole.STUDENT)
    club_name = Column(String(100), nullable=True)

    # Relationships
    events = relationship("Event", back_populates="organizer", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="reviewer", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', role='{self.role.value}')>"


class Venue(Base):
    __tablename__ = "venues"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), unique=True, nullable=False)
    capacity = Column(Integer, nullable=False)
    type = Column(SAEnum(VenueType), nullable=False)
    status = Column(SAEnum(VenueStatus), nullable=False, default=VenueStatus.ACTIVE)
    equipment = Column(Text, nullable=True, default="[]")  # JSON list
    maintenance_start = Column(DateTime, nullable=True)
    maintenance_end = Column(DateTime, nullable=True)

    # Relationships
    events = relationship("Event", back_populates="venue")

    @property
    def equipment_list(self) -> list[str]:
        try:
            return json.loads(self.equipment) if self.equipment else []
        except (json.JSONDecodeError, TypeError):
            return []

    @equipment_list.setter
    def equipment_list(self, value: list[str]):
        self.equipment = json.dumps(value)

    def __repr__(self):
        return f"<Venue(id={self.id}, name='{self.name}', capacity={self.capacity})>"


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(SAEnum(EventCategory), nullable=False)
    organizer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False)
    expected_participants = Column(Integer, nullable=False, default=0)
    start_datetime = Column(DateTime, nullable=False)
    end_datetime = Column(DateTime, nullable=False)
    status = Column(SAEnum(EventStatus), nullable=False, default=EventStatus.DRAFT)
    equipment_required = Column(Text, nullable=True, default="[]")  # JSON list
    remarks = Column(Text, nullable=True)
    cancellation_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    organizer = relationship("User", back_populates="events")
    venue = relationship("Venue", back_populates="events")
    reviews = relationship("Review", back_populates="event", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="event")
    audit_logs = relationship("AuditLog", back_populates="event", cascade="all, delete-orphan")

    @property
    def equipment_list(self) -> list[str]:
        try:
            return json.loads(self.equipment_required) if self.equipment_required else []
        except (json.JSONDecodeError, TypeError):
            return []

    @equipment_list.setter
    def equipment_list(self, value: list[str]):
        self.equipment_required = json.dumps(value)

    def __repr__(self):
        return f"<Event(id={self.id}, title='{self.title}', status='{self.status.value}')>"


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    decision = Column(SAEnum(ReviewDecision), nullable=False)
    comment = Column(Text, nullable=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    event = relationship("Event", back_populates="reviews")
    reviewer = relationship("User", back_populates="reviews")

    def __repr__(self):
        return f"<Review(id={self.id}, event_id={self.event_id}, decision='{self.decision.value}')>"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    message = Column(Text, nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=True)
    is_read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="notifications")
    event = relationship("Event", back_populates="notifications")

    def __repr__(self):
        return f"<Notification(id={self.id}, user_id={self.user_id}, read={self.is_read})>"


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    action = Column(String(50), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    event = relationship("Event", back_populates="audit_logs")
    user = relationship("User")

    def __repr__(self):
        return f"<AuditLog(id={self.id}, event_id={self.event_id}, action='{self.action}')>"
