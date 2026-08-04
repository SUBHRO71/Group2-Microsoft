from abc import ABC, abstractmethod
from typing import Optional
from models.user import User

class UserInterface(ABC):
    """Abstract interface for user data access."""

    @abstractmethod
    def get_user(self, user_id: str) -> Optional[User]:
        """Retrieve a user by their ID."""
        pass
