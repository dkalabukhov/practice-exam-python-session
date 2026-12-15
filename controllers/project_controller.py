from datetime import datetime
from models.project import Project
from database.database_manager import DatabaseManager
from models.task import Task

class ProjectController:
    def __init__(self, db_manager) -> None:
        self.db_manager: DatabaseManager = db_manager

    @staticmethod
    def _is_valid_id(project_id) -> bool:
        return isinstance(project_id, int) and not isinstance(project_id, bool) and project_id > 0

    def add_project(self, name, description, start_date, end_date) -> int:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Название проекта не может быть пустым")
        if not isinstance(description, str):
            raise ValueError("Описание проекта должно быть строкой")
        if not isinstance(start_date, datetime) or not isinstance(end_date, datetime):
            raise ValueError("Даты проекта должны быть datetime")
        if start_date >= end_date:
            raise ValueError("Дата начала должна быть раньше даты окончания")

        try:
            project = Project(
                name=name,
                description=description,
                start_date=start_date,
                end_date=end_date,
            )
        except ValueError as error:
            raise ValueError(f"Ошибка создания проекта: {error}") from error

        return self.db_manager.add_project(project=project)

    def get_project(self, project_id) -> Project | None:
        if not self._is_valid_id(project_id):
            return None

        return self.db_manager.get_project_by_id(project_id=project_id)

    def get_all_projects(self) -> list[Project]:
        return self.db_manager.get_all_projects()

    def update_project(self, project_id, **kwargs) -> bool:
        allowed_fields = {
            "name",
            "description",
            "start_date",
            "end_date",
            "status",
        }

        if not self._is_valid_id(project_id) or not kwargs:
            return False
        if not kwargs.keys() <= allowed_fields:
            return False

        if "name" in kwargs and (
            not isinstance(kwargs["name"], str) or not kwargs["name"].strip()
        ):
            return False
        if "description" in kwargs and not isinstance(kwargs["description"], str):
            return False
        if "status" in kwargs and kwargs["status"] not in Project.VALID_STATUSES:
            return False
        if any(
            field in kwargs and not isinstance(kwargs[field], datetime)
            for field in ("start_date", "end_date")
        ):
            return False

        if "start_date" in kwargs or "end_date" in kwargs:
            project = self.db_manager.get_project_by_id(project_id=project_id)
            if project is None:
                return False

            start_date = kwargs.get("start_date", project.start_date)
            end_date = kwargs.get("end_date", project.end_date)
            if start_date >= end_date:
                return False

        return self.db_manager.update_project(project_id=project_id, **kwargs)

    def delete_project(self, project_id) -> bool:
        if not self._is_valid_id(project_id):
            return False

        return self.db_manager.delete_project(project_id=project_id)

    def update_project_status(self, project_id, new_status) -> bool:
        if not self._is_valid_id(project_id) or new_status not in Project.VALID_STATUSES:
            return False

        status_dict = {
            "status": new_status
        }

        return self.db_manager.update_project(project_id=project_id, **status_dict)

    def get_project_progress(self, project_id) -> float:
        if not self._is_valid_id(project_id):
            return 0.0

        tasks: list[Task] = self.db_manager.get_tasks_by_project(project_id=project_id)

        if not tasks:
            return 0.0

        unfinished_tasks = [task for task in tasks if task.status != "completed"]

        return (len(unfinished_tasks) / len(tasks)) * 100.0
