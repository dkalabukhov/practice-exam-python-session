from datetime import datetime, timedelta

import pytest

from models.project import Project
from models.task import Task
from models.user import User


class TestTask:
    def test_creation_sets_default_values(self):
        due_date = datetime.now() + timedelta(days=1)

        task = Task("Task", "Description", 1, due_date, 10, 20)

        assert task.id is None
        assert task.title == "Task"
        assert task.description == "Description"
        assert task.priority == 1
        assert task.status == "pending"
        assert task.due_date == due_date
        assert task.project_id == 10
        assert task.assignee_id == 20

    @pytest.mark.parametrize("priority", [1, 2, 3])
    def test_creation_accepts_valid_priority(self, priority):
        task = Task("Task", "Description", priority, datetime.now(), 1, 1)

        assert task.priority == priority

    @pytest.mark.parametrize("priority", [0, 4, -1])
    def test_creation_rejects_invalid_priority(self, priority):
        with pytest.raises(ValueError):
            Task("Task", "Description", priority, datetime.now(), 1, 1)

    @pytest.mark.parametrize("status", ["pending", "in_progress", "completed"])
    def test_update_status_accepts_valid_status(self, status):
        task = Task("Task", "Description", 1, datetime.now(), 1, 1)

        assert task.update_status(status) is True
        assert task.status == status

    def test_update_status_rejects_invalid_status_without_changing_task(self):
        task = Task("Task", "Description", 1, datetime.now(), 1, 1)

        assert task.update_status("invalid") is False
        assert task.status == "pending"

    def test_is_overdue_checks_due_date_and_completed_status(self):
        overdue_task = Task("Overdue", "", 1, datetime.now() - timedelta(seconds=1), 1, 1)
        future_task = Task("Future", "", 1, datetime.now() + timedelta(days=1), 1, 1)
        completed_task = Task("Completed", "", 1, datetime.now() - timedelta(days=1), 1, 1)
        completed_task.update_status("completed")

        assert overdue_task.is_overdue() is True
        assert future_task.is_overdue() is False
        assert completed_task.is_overdue() is False

    def test_to_dict_returns_all_task_fields(self):
        due_date = datetime.now()
        task = Task("Task", "Description", 2, due_date, 3, 4)

        assert task.to_dict() == {
            "id": None,
            "title": "Task",
            "description": "Description",
            "priority": 2,
            "status": "pending",
            "due_date": due_date,
            "project_id": 3,
            "assignee_id": 4,
        }


class TestProject:
    def test_creation_sets_default_values(self):
        start_date = datetime.now()
        end_date = start_date + timedelta(days=10)

        project = Project("Project", "Description", start_date, end_date)

        assert project.id is None
        assert project.name == "Project"
        assert project.description == "Description"
        assert project.start_date == start_date
        assert project.end_date == end_date
        assert project.status == "active"

    @pytest.mark.parametrize("status", ["active", "completed", "on_hold"])
    def test_update_status_accepts_valid_status(self, status):
        project = Project("Project", "Description", datetime.now(), datetime.now() + timedelta(days=1))

        assert project.update_status(status) is True
        assert project.status == status

    def test_update_status_rejects_invalid_status(self):
        project = Project("Project", "Description", datetime.now(), datetime.now() + timedelta(days=1))

        with pytest.raises(ValueError):
            project.update_status("invalid")

        assert project.status == "active"

    def test_get_progress_handles_boundaries(self):
        now = datetime.now()
        before_start = Project("Before", "", now + timedelta(days=1), now + timedelta(days=2))
        after_end = Project("After", "", now - timedelta(days=2), now - timedelta(days=1))
        completed = Project("Completed", "", now, now + timedelta(days=1))
        completed.update_status("completed")

        assert before_start.get_progress() == 0.0
        assert after_end.get_progress() == 100.0
        assert completed.get_progress() == 100.0

    def test_get_progress_calculates_elapsed_time(self):
        now = datetime.now()
        project = Project(
            "Project",
            "Description",
            now - timedelta(days=5),
            now + timedelta(days=5),
        )

        assert project.get_progress() == pytest.approx(50.0, abs=1.0)

    def test_to_dict_returns_all_project_fields(self):
        start_date = datetime.now()
        end_date = start_date + timedelta(days=1)
        project = Project("Project", "Description", start_date, end_date)

        assert project.to_dict() == {
            "name": "Project",
            "description": "Description",
            "start_date": start_date,
            "end_date": end_date,
            "status": "active",
        }


class TestUser:
    def test_creation_sets_default_values(self):
        before = datetime.now()
        user = User("alice", "alice@example.com", "developer")
        after = datetime.now()

        assert user.id is None
        assert user.username == "alice"
        assert user.email == "alice@example.com"
        assert user.role == "developer"
        assert before <= user.registration_date <= after

    @pytest.mark.parametrize("role", ["admin", "manager", "developer"])
    def test_creation_accepts_valid_role(self, role):
        user = User("alice", "alice@example.com", role)

        assert user.role == role

    @pytest.mark.parametrize("role", ["", "user", "Manager"])
    def test_creation_rejects_invalid_role(self, role):
        with pytest.raises(ValueError):
            User("alice", "alice@example.com", role)

    @pytest.mark.parametrize("email", ["alice@example.com", "a.b+tag@example.co.uk"])
    def test_email_validation_accepts_valid_email(self, email):
        user = User("alice", email, "developer")

        assert user._is_valid_email(email) is True

    @pytest.mark.parametrize("email", ["alice", "alice@", "@example.com", "alice @example.com"])
    def test_email_validation_rejects_invalid_email(self, email):
        with pytest.raises(ValueError):
            User("alice", email, "developer")

    def test_update_info_updates_all_provided_fields(self):
        user = User("alice", "alice@example.com", "developer")

        user.update_info("bob", "bob@example.com", "manager")

        assert user.username == "bob"
        assert user.email == "bob@example.com"
        assert user.role == "manager"

    def test_update_info_preserves_omitted_fields(self):
        user = User("alice", "alice@example.com", "developer")

        user.update_info(username="bob")

        assert user.username == "bob"
        assert user.email == "alice@example.com"
        assert user.role == "developer"

    def test_update_info_rejects_invalid_email_and_role(self):
        user = User("alice", "alice@example.com", "developer")

        with pytest.raises(ValueError):
            user.update_info(email="invalid")
        with pytest.raises(ValueError):
            user.update_info("bob", "bob@example.com", "invalid")

    def test_to_dict_returns_all_user_fields(self):
        user = User("alice", "alice@example.com", "developer")

        data = user.to_dict()

        assert data["id"] is None
        assert data["username"] == "alice"
        assert data["email"] == "alice@example.com"
        assert data["role"] == "developer"
        assert data["registration_date"] == user.registration_date
