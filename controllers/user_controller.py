import re
from models.user import User
from database.database_manager import DatabaseManager

class UserController:
    def __init__(self, db_manager) -> None:
        self.db_manager: DatabaseManager = db_manager

    @staticmethod
    def _is_valid_id(user_id) -> bool:
        return isinstance(user_id, int) and not isinstance(user_id, bool) and user_id > 0

    @staticmethod
    def _is_valid_email(email) -> bool:
        return (
            isinstance(email, str)
            and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None
        )

    def add_user(self, username, email, role) -> int:
        if not isinstance(username, str) or not username.strip():
            raise ValueError("Имя пользователя не может быть пустым")
        if not self._is_valid_email(email):
            raise ValueError("Передан некорректный email")
        if role not in User.AVAILABLE_ROLES:
            raise ValueError("Роль должна быть admin, manager или developer")

        try:
            user = User (
                username=username,
                email=email,
                role=role
            )
        except ValueError as error:
            raise ValueError(f"Ошибка создания пользователя: {error}") from error

        return self.db_manager.add_user(user)

    def get_user(self, user_id) -> User | None:
        if not self._is_valid_id(user_id):
            return None

        return self.db_manager.get_user_by_id(user_id)

    def get_all_users(self) -> list[User]:
        return self.db_manager.get_all_users()

    def update_user(self, user_id, **kwargs) -> bool:
        allowed_fields = {"username", "email", "role"}

        if not self._is_valid_id(user_id):
            return False
        if not kwargs or not kwargs.keys() <= allowed_fields:
            return False
        if "username" in kwargs and (
            not isinstance(kwargs["username"], str) or not kwargs["username"].strip()
        ):
            return False
        if "email" in kwargs and not self._is_valid_email(kwargs["email"]):
            return False
        if "role" in kwargs and kwargs["role"] not in User.AVAILABLE_ROLES:
            return False

        return self.db_manager.update_user(user_id=user_id, **kwargs)

    def delete_user(self, user_id) -> bool:
        if not self._is_valid_id(user_id):
            return False

        return self.db_manager.delete_user(user_id=user_id)

    def get_user_tasks(self, user_id) -> list:
        if not self._is_valid_id(user_id):
            return []

        return self.db_manager.get_tasks_by_user(user_id)
