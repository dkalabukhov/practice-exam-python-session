from datetime import datetime
from itertools import count


class Task:
    """Модель задачи проекта."""

    VALID_STATUSES = {"pending", "in_progress", "completed"}
    _id_generator = count(1)

    def __init__(
        self,
        title: str,
        description: str,
        priority: int,
        due_date: datetime,
        project_id: int,
        assignee_id: int,
    ) -> None:
        if priority not in (1, 2, 3):
            raise ValueError("Priority must be 1, 2 or 3")
        
        self.id: int = next(self._id_generator)
        self.title = title
        self.description = description
        self.priority = priority
        self.status = "pending"
        self.due_date = due_date
        self.project_id = project_id
        self.assignee_id = assignee_id

    def update_status(self, new_status: str) -> bool:
        """Обновить статус, если он входит в список допустимых."""
        if new_status not in self.VALID_STATUSES:
            return False

        self.status = new_status
        return True

    def is_overdue(self) -> bool:
        return self.status != "completed" and self.due_date < datetime.now()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "due_date": self.due_date,
            "project_id": self.project_id,
            "assignee_id": self.assignee_id,
        }
