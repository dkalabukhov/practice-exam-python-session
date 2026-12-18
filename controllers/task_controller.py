from datetime import datetime
from models.task import Task
from database.database_manager import DatabaseManager

class TaskController:
    def __init__(self, db_manager) -> None:
        self.db_manager: DatabaseManager = db_manager

    def add_task(self, title, description, priority, due_date, project_id, assignee_id) -> int:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Название задачи не может быть пустым")
        if not isinstance(description, str):
            raise ValueError("Описание задачи должно быть строкой")
        if (
            not isinstance(priority, int)
            or isinstance(priority, bool)
            or priority not in (1, 2, 3)
        ):
            raise ValueError("Приоритет должен быть 1, 2 или 3")
        if not isinstance(due_date, datetime):
            raise ValueError("Срок выполнения должен быть datetime")
        if (
            not isinstance(project_id, int)
            or isinstance(project_id, bool)
            or not isinstance(assignee_id, int)
            or isinstance(assignee_id, bool)
        ):
            raise ValueError("ID проекта и исполнителя должны быть int")

        try:
            task = Task(
                title=title,
                description=description,
                priority=priority,
                due_date=due_date,
                project_id=project_id,
                assignee_id=assignee_id,
            )
        except ValueError as error:
            raise ValueError(f"Ошибка создания задачи: {error}") from error

        return self.db_manager.add_task(task)

    def get_task(self, task_id) -> Task | None:
        return self.db_manager.get_task_by_id(task_id)

    def get_all_tasks(self) -> list[Task]:
        return self.db_manager.get_all_tasks()

    def update_task(self, task_id, **kwargs) -> bool:
        allowed_fields = {
            "title",
            "description",
            "priority",
            "status",
            "due_date",
            "project_id",
            "assignee_id",
        }

        if not kwargs or not kwargs.keys() <= allowed_fields:
            return False

        for field, value in kwargs.items():
            if field == "title" and (
                not isinstance(value, str) or not value.strip()
            ):
                return False
            if field == "description" and value is not None and not isinstance(value, str):
                return False
            if field == "priority" and (
                not isinstance(value, int)
                or isinstance(value, bool)
                or value not in (1, 2, 3)
            ):
                return False
            if field == "status" and value not in Task.VALID_STATUSES:
                return False
            if field == "due_date" and not isinstance(value, datetime):
                return False
            if field in {"project_id", "assignee_id"} and value is not None and (
                not isinstance(value, int) or isinstance(value, bool)
            ):
                return False

        return self.db_manager.update_task(task_id, **kwargs)

    def delete_task(self, task_id) -> bool:
        return self.db_manager.delete_task(task_id=task_id)

    def search_tasks(self, query) -> list[Task]:
        return self.db_manager.search_tasks(query)

    def update_task_status(self, task_id, new_status) -> bool:
        if new_status not in Task.VALID_STATUSES:
            return False

        status_dict = {
            "status": new_status
        }

        return self.db_manager.update_task(task_id=task_id, **status_dict)

    def get_overdue_tasks(self) -> list[Task]:
        return [task for task in self.db_manager.get_all_tasks() if task.is_overdue()]

    def get_tasks_by_project(self, project_id) -> list[Task]:
        return self.db_manager.get_tasks_by_project(project_id=project_id)

    def get_tasks_by_user(self, user_id) -> list[Task]:
        return self.db_manager.get_tasks_by_user(user_id=user_id)

    def get_tasks_by_priority(self, priority: int) -> list[Task]:
        if priority not in (1, 2, 3):
            raise ValueError("Приоритет должен быть 1, 2 или 3")

        return self.db_manager.get_tasks_by_priority(priority=priority)