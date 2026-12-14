from datetime import datetime

class Project:
    """Модель проекта."""

    VALID_STATUSES = {"active", "completed", "on_hold"}


    def __init__(
        self,
        name: str,
        description: str,
        start_date: datetime,
        end_date: datetime) -> None:

        self.id: int | None = None
        self.name = name
        self.description = description
        self.start_date = start_date
        self.end_date = end_date
        self.status = "active"       

    def update_status(self, new_status) -> bool:
        if new_status not in self.VALID_STATUSES:
            raise ValueError("Status must be active, completed or on_hold")

        self.status = new_status
        return True

    def get_progress(self) -> float:
        if self.status == "completed":
            return 100.0

        duration = (self.end_date - self.start_date).total_seconds()
        if duration <= 0:
            return 0.0

        elapsed = (datetime.now() - self.start_date).total_seconds()
        progress = elapsed / duration * 100
        return max(0.0, min(progress, 100.0))

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "status": self.status
        }
