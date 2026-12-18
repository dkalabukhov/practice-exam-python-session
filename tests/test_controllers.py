from datetime import datetime, timedelta

import pytest

from controllers.project_controller import ProjectController
from controllers.task_controller import TaskController
from controllers.user_controller import UserController
from database.database_manager import DatabaseManager


@pytest.fixture
def db_manager(tmp_path):
    db = DatabaseManager(str(tmp_path / "controllers.db"))
    db.create_tables()
    yield db
    db.close()


@pytest.fixture
def controllers(db_manager):
    return {
        "db": db_manager,
        "projects": ProjectController(db_manager),
        "tasks": TaskController(db_manager),
        "users": UserController(db_manager),
    }


def create_project_and_user(controllers):
    now = datetime.now()
    project_id = controllers["projects"].add_project(
        "Project",
        "Description",
        now,
        now + timedelta(days=10),
    )
    user_id = controllers["users"].add_user(
        "alice",
        "alice@example.com",
        "developer",
    )
    return project_id, user_id


class TestTaskController:
    def test_task_crud(self, controllers):
        project_id, user_id = create_project_and_user(controllers)
        task_controller = controllers["tasks"]
        due_date = datetime.now() + timedelta(days=1)

        task_id = task_controller.add_task(
            "Old title",
            "Description",
            1,
            due_date,
            project_id,
            user_id,
        )
        assert isinstance(task_id, int)
        assert task_controller.get_task(task_id).title == "Old title"
        assert len(task_controller.get_all_tasks()) == 1

        assert task_controller.update_task(
            task_id,
            title="New title",
            description="Updated",
            priority=3,
        )
        task = task_controller.get_task(task_id)
        assert task.title == "New title"
        assert task.description == "Updated"
        assert task.priority == 3

        assert task_controller.delete_task(task_id) is True
        assert task_controller.get_task(task_id) is None
        assert task_controller.delete_task(task_id) is False

    def test_task_search_and_filters(self, controllers):
        project_id, user_id = create_project_and_user(controllers)
        task_controller = controllers["tasks"]
        due_date = datetime.now() + timedelta(days=1)

        first_id = task_controller.add_task(
            "Important task", "Urgent description", 1, due_date, project_id, user_id
        )
        second_id = task_controller.add_task(
            "Regular task", "Routine description", 2, due_date, project_id, user_id
        )

        assert [task.id for task in task_controller.search_tasks("Important")] == [first_id]
        assert [task.id for task in task_controller.search_tasks("Routine")] == [second_id]
        assert [task.id for task in task_controller.get_tasks_by_project(project_id)] == [
            first_id,
            second_id,
        ]
        assert [task.id for task in task_controller.get_tasks_by_user(user_id)] == [
            first_id,
            second_id,
        ]
        assert [task.id for task in task_controller.get_tasks_by_priority(1)] == [first_id]
        assert [task.id for task in task_controller.get_tasks_by_priority(2)] == [second_id]

    def test_task_status_and_overdue_business_logic(self, controllers):
        project_id, user_id = create_project_and_user(controllers)
        task_controller = controllers["tasks"]
        overdue_id = task_controller.add_task(
            "Overdue", "", 1, datetime.now() - timedelta(days=1), project_id, user_id
        )
        completed_id = task_controller.add_task(
            "Completed", "", 1, datetime.now() - timedelta(days=1), project_id, user_id
        )

        assert task_controller.update_task_status(completed_id, "completed")
        assert task_controller.update_task_status(overdue_id, "in_progress")
        assert not task_controller.update_task_status(overdue_id, "invalid")
        assert [task.id for task in task_controller.get_overdue_tasks()] == [overdue_id]

    def test_task_validation_errors(self, controllers):
        project_id, user_id = create_project_and_user(controllers)
        task_controller = controllers["tasks"]
        due_date = datetime.now()

        with pytest.raises(ValueError):
            task_controller.add_task("", "Description", 1, due_date, project_id, user_id)
        with pytest.raises(ValueError):
            task_controller.add_task("Task", "Description", 4, due_date, project_id, user_id)
        with pytest.raises(ValueError):
            task_controller.add_task("Task", "Description", 1, "tomorrow", project_id, user_id)
        with pytest.raises(ValueError):
            task_controller.add_task("Task", "Description", 1, due_date, "1", user_id)

        task_id = task_controller.add_task(
            "Task", "Description", 1, due_date, project_id, user_id
        )
        assert not task_controller.update_task(task_id, priority=5)
        assert not task_controller.update_task(task_id, status="unknown")
        assert not task_controller.update_task(task_id, unknown_field="value")
        with pytest.raises(ValueError):
            task_controller.get_tasks_by_priority(0)


class TestProjectController:
    def test_project_crud_and_status(self, controllers):
        project_controller = controllers["projects"]
        now = datetime.now()

        project_id = project_controller.add_project(
            "Old project", "Description", now, now + timedelta(days=5)
        )
        assert project_controller.get_project(project_id).name == "Old project"
        assert len(project_controller.get_all_projects()) == 1

        assert project_controller.update_project(
            project_id, name="New project", description="Updated"
        )
        assert project_controller.get_project(project_id).name == "New project"
        assert project_controller.update_project_status(project_id, "completed")
        assert project_controller.get_project(project_id).status == "completed"
        assert project_controller.delete_project(project_id)
        assert project_controller.get_project(project_id) is None

    def test_project_progress_counts_unfinished_tasks(self, controllers):
        project_id, user_id = create_project_and_user(controllers)
        task_controller = controllers["tasks"]
        project_controller = controllers["projects"]
        due_date = datetime.now() + timedelta(days=1)

        first_id = task_controller.add_task("First", "", 1, due_date, project_id, user_id)
        second_id = task_controller.add_task("Second", "", 1, due_date, project_id, user_id)

        assert project_controller.get_project_progress(project_id) == 100.0
        task_controller.update_task_status(first_id, "completed")
        assert project_controller.get_project_progress(project_id) == 50.0
        task_controller.update_task_status(second_id, "completed")
        assert project_controller.get_project_progress(project_id) == 0.0

    def test_project_validation_errors(self, controllers):
        project_controller = controllers["projects"]
        now = datetime.now()

        with pytest.raises(ValueError):
            project_controller.add_project("", "Description", now, now + timedelta(days=1))
        with pytest.raises(ValueError):
            project_controller.add_project("Project", "Description", now, now)
        with pytest.raises(ValueError):
            project_controller.add_project("Project", "Description", "today", now)

        assert project_controller.get_project(0) is None
        assert not project_controller.update_project(0, name="Project")
        assert not project_controller.update_project_status(1, "unknown")
        assert project_controller.get_project_progress(0) == 0.0


class TestUserController:
    def test_user_crud(self, controllers):
        user_controller = controllers["users"]

        user_id = user_controller.add_user("alice", "alice@example.com", "developer")
        assert user_controller.get_user(user_id).username == "alice"
        assert len(user_controller.get_all_users()) == 1
        assert user_controller.update_user(
            user_id,
            username="bob",
            email="bob@example.com",
            role="manager",
        )
        user = user_controller.get_user(user_id)
        assert user.username == "bob"
        assert user.email == "bob@example.com"
        assert user.role == "manager"
        assert user_controller.delete_user(user_id)
        assert user_controller.get_user(user_id) is None

    def test_user_tasks_business_logic(self, controllers):
        project_id, user_id = create_project_and_user(controllers)
        task_controller = controllers["tasks"]
        task_id = task_controller.add_task(
            "Assigned task",
            "Description",
            1,
            datetime.now() + timedelta(days=1),
            project_id,
            user_id,
        )

        assert [task.id for task in controllers["users"].get_user_tasks(user_id)] == [task_id]

    def test_user_validation_errors(self, controllers):
        user_controller = controllers["users"]

        with pytest.raises(ValueError):
            user_controller.add_user("", "alice@example.com", "developer")
        with pytest.raises(ValueError):
            user_controller.add_user("alice", "invalid", "developer")
        with pytest.raises(ValueError):
            user_controller.add_user("alice", "alice@example.com", "invalid")

        user_id = user_controller.add_user("alice", "alice@example.com", "developer")
        assert not user_controller.update_user(user_id, email="invalid")
        assert not user_controller.update_user(user_id, role="invalid")
        assert not user_controller.update_user(user_id, unknown="value")
        assert user_controller.get_user(0) is None
        assert user_controller.get_user_tasks(0) == []
