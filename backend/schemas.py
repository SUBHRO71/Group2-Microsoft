"""
Pydantic schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator


# ── Event Schemas ─────────────────────────────────────────────────────────────

class EventCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category: str
    organizer_id: int
    venue_id: int
    expected_participants: int = Field(..., gt=0)
    start_datetime: datetime
    end_datetime: datetime
    equipment_required: list[str] = Field(default_factory=list)
    remarks: Optional[str] = None

    @field_validator("end_datetime")
    @classmethod
    def end_after_start(cls, v, info):
        if "start_datetime" in info.data and v <= info.data["start_datetime"]:
            raise ValueError("End datetime must be after start datetime")
        return v


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    venue_id: Optional[int] = None
    expected_participants: Optional[int] = None
    start_datetime: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    equipment_required: Optional[list[str]] = None
    remarks: Optional[str] = None


class EventResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: str
    organizer_id: int
    organizer_name: str = ""
    organizer_club: Optional[str] = None
    venue_id: int
    venue_name: str = ""
    expected_participants: int
    start_datetime: datetime
    end_datetime: datetime
    status: str
    equipment_required: list[str] = Field(default_factory=list)
    remarks: Optional[str]
    cancellation_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CancelRequest(BaseModel):
    reason: str = Field(..., min_length=1)


# ── Venue Schemas ─────────────────────────────────────────────────────────────

class VenueCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    capacity: int = Field(..., gt=0)
    type: str
    equipment: list[str] = Field(default_factory=list)


class VenueUpdate(BaseModel):
    name: Optional[str] = None
    capacity: Optional[int] = None
    type: Optional[str] = None
    status: Optional[str] = None
    equipment: Optional[list[str]] = None


class MaintenanceRequest(BaseModel):
    maintenance_start: datetime
    maintenance_end: datetime

    @field_validator("maintenance_end")
    @classmethod
    def end_after_start(cls, v, info):
        if "maintenance_start" in info.data and v <= info.data["maintenance_start"]:
            raise ValueError("Maintenance end must be after start")
        return v


class VenueResponse(BaseModel):
    id: int
    name: str
    capacity: int
    type: str
    status: str
    equipment: list[str] = Field(default_factory=list)
    maintenance_start: Optional[datetime] = None
    maintenance_end: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ── Review Schemas ────────────────────────────────────────────────────────────

class ReviewCreate(BaseModel):
    event_id: int
    reviewer_id: int
    decision: str  # "approved" or "rejected"
    comment: Optional[str] = None

    @field_validator("comment")
    @classmethod
    def comment_required_for_rejection(cls, v, info):
        if info.data.get("decision") == "rejected" and not v:
            raise ValueError("Comment is required for rejection")
        return v


class ReviewResponse(BaseModel):
    id: int
    event_id: int
    reviewer_id: int
    reviewer_name: str = ""
    decision: str
    comment: Optional[str]
    timestamp: datetime

    model_config = {"from_attributes": True}


# ── Conflict Schemas ──────────────────────────────────────────────────────────

class ConflictCheckRequest(BaseModel):
    venue_id: int
    start_datetime: datetime
    end_datetime: datetime
    expected_participants: int = 0
    exclude_event_id: Optional[int] = None


class ConflictDetail(BaseModel):
    type: str  # "overlap", "maintenance", "capacity", "venue_disabled"
    message: str
    conflicting_event_id: Optional[int] = None


class ConflictCheckResponse(BaseModel):
    can_submit: bool
    conflicts: list[ConflictDetail] = Field(default_factory=list)


# ── Notification Schemas ──────────────────────────────────────────────────────

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    message: str
    event_id: Optional[int]
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Analytics Schemas ─────────────────────────────────────────────────────────

class KPISummary(BaseModel):
    total_events: int = 0
    pending: int = 0
    approved: int = 0
    rejected: int = 0
    cancelled: int = 0
    completed: int = 0
    utilization_pct: float = 0.0
    avg_approval_hours: float = 0.0


# ── Search Schemas ────────────────────────────────────────────────────────────

class SearchRequest(BaseModel):
    query: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None
    venue_id: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


# ── Audit Log Schemas ─────────────────────────────────────────────────────────

class AuditLogResponse(BaseModel):
    id: int
    event_id: int
    event_title: str = ""
    action: str
    user_id: int
    user_name: str = ""
    details: Optional[str]
    timestamp: datetime

    model_config = {"from_attributes": True}
