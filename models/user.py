from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    USER = "User"
    ADMIN = "Admin"

@dataclass
class User:
    """Represents an application user."""
    user_id: str
    full_name: str
    email: str
    role: UserRole
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
