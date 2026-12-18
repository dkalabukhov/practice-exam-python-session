from datetime import datetime
import re

class User:
    AVAILABLE_ROLES = {"admin", "manager", "developer"}

    def __init__(
        self,
        username: str,
        email: str,
        role: str) -> None:

        if role not in self.AVAILABLE_ROLES:
            raise ValueError("Приоритет должен быть admin, manager или developer")

        if not self._is_valid_email(email):
            raise ValueError("Передан некорректный email")

        self.id: int | None = None
        self.username = username
        self.email = email
        self.role = role
        self.registration_date: datetime = datetime.now()

    def _is_valid_email(self, email: str) -> bool:
        """Проверить базовый формат email-адреса."""
        if not isinstance(email, str):
            return False

        return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None

    def update_info(self, username=None, email=None, role=None) -> None:
        if username is not None:
            self.username = username

        if email is not None:
            if not self._is_valid_email(email):
                raise ValueError("Invalid email")
            self.email = email

        if role is not None:
            if role not in self.AVAILABLE_ROLES:
                raise ValueError("Role must be admin, manager or developer")
            self.role = role

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "registration_date": self.registration_date
        }
