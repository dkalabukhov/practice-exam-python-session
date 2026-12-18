import sqlite3
from datetime import datetime, timedelta

import pytest

from database.database_manager import DatabaseManager
from models.project import Project
from models.task import Task
from models.user import User


@pytest.fixture
def db(tmp_path):
    manager = DatabaseManager(str(tmp_path / "database.db"))
    manager.create_tables()
    yield manager
    manager.close()


def seed_project_and_user(db):
    now = datetime.now()
    project = Project("Project", "Description", now, now + timedelta(days=5))
    user = User("alice", "alice@example.com", "developer")
    project_id = db.add_project(project)
    user_id = db.add_user(user)
    return project_id, user_id


class TestDatabaseSchema:
    def test_create_tables_creates_all_tables(self, db):
        tables = {
            row[0]
            for row in db.connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

        assert {"users", "projects", "tasks"}.issubset(tables)
        assert db.connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1

        task_columns = {
            row[1]
            for row in db.connection.execute("PRAGMA table_info(tasks)")
        }
        assert {
            "id",
            "title",
            "description",
            "priority",
            "status",
            "due_date",
            "project_id",
            "assignee_id",
        }.issubset(task_columns)

    def test_create_tables_is_idempotent(self, db):
        db.create_tables()
        db.create_tables()

        tables = {
            row[0]
            for row in db.connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert {"users", "projects", "tasks"}.issubset(tables)


class TestTaskDatabaseOperations:
    def test_task_crud_and_datetime_round_trip(self, db):
        project_id, user_id = seed_project_and_user(db)
        due_date = datetime.now() + timedelta(days=1)
        task = Task("Task", "Description", 1, due_date, project_id, user_id)

        task_id = db.add_task(task)
        loaded = db.get_task_by_id(task_id)

        assert task.id == task_id
        assert loaded is not None
        assert loaded.title == "Task"
        assert loaded.due_date == due_date
        assert loaded.status == "pending"
        assert len(db.get_all_tasks()) == 1

        assert db.update_task(task_id, title="Updated", priority=3)
        loaded = db.get_task_by_id(task_id)
        assert loaded.title == "Updated"
        assert loaded.priority == 3

        assert db.delete_task(task_id)
        assert db.get_task_by_id(task_id) is None
        assert db.delete_task(task_id) is False

    def test_task_search_and_filters(self, db):
        project_id, user_id = seed_project_and_user(db)
        due_date = datetime.now() + timedelta(days=1)
        first_id = db.add_task(
            Task("Important", "Urgent details", 1, due_date, project_id, user_id)
        )
        second_id = db.add_task(
            Task("Regular", "Routine details", 2, due_date, project_id, user_id)
        )

        assert [task.id for task in db.search_tasks("Important")] == [first_id]
        assert [task.id for task in db.search_tasks("Urgent")] == [first_id]
        assert [task.id for task in db.get_tasks_by_project(project_id)] == [first_id, second_id]
        assert [task.id for task in db.get_tasks_by_user(user_id)] == [first_id, second_id]
        assert [task.id for task in db.get_tasks_by_priority(2)] == [second_id]

    def test_task_update_rejects_empty_or_unknown_fields(self, db):
        project_id, user_id = seed_project_and_user(db)
        task_id = db.add_task(
            Task("Task", "Description", 1, datetime.now(), project_id, user_id)
        )

        assert db.update_task(task_id) is False
        assert db.update_task(task_id, unknown="value") is False
        assert db.update_task(999, title="Missing") is False


class TestProjectDatabaseOperations:
    def test_project_crud_and_datetime_round_trip(self, db):
        start_date = datetime.now()
        end_date = start_date + timedelta(days=10)
        project = Project("Project", "Description", start_date, end_date)

        project_id = db.add_project(project)
        loaded = db.get_project_by_id(project_id)

        assert project.id == project_id
        assert loaded is not None
        assert loaded.start_date == start_date
        assert loaded.end_date == end_date
        assert len(db.get_all_projects()) == 1

        assert db.update_project(project_id, name="Updated", status="on_hold")
        loaded = db.get_project_by_id(project_id)
        assert loaded.name == "Updated"
        assert loaded.status == "on_hold"

        assert db.delete_project(project_id)
        assert db.get_project_by_id(project_id) is None

    def test_project_update_rejects_empty_or_unknown_fields(self, db):
        now = datetime.now()
        project_id = db.add_project(
            Project("Project", "Description", now, now + timedelta(days=1))
        )

        assert db.update_project(project_id) is False
        assert db.update_project(project_id, unknown="value") is False
        assert db.update_project(999, name="Missing") is False


class TestUserDatabaseOperations:
    def test_user_crud_and_datetime_round_trip(self, db):
        user = User("alice", "alice@example.com", "developer")
        user_id = db.add_user(user)
        loaded = db.get_user_by_id(user_id)

        assert user.id == user_id
        assert loaded is not None
        assert loaded.username == "alice"
        assert loaded.email == "alice@example.com"
        assert loaded.registration_date == user.registration_date
        assert len(db.get_all_users()) == 1

        assert db.update_user(user_id, username="bob", role="manager")
        loaded = db.get_user_by_id(user_id)
        assert loaded.username == "bob"
        assert loaded.role == "manager"

        assert db.delete_user(user_id)
        assert db.get_user_by_id(user_id) is None

    def test_user_update_rejects_empty_or_unknown_fields(self, db):
        user_id = db.add_user(User("alice", "alice@example.com", "developer"))

        assert db.update_user(user_id) is False
        assert db.update_user(user_id, unknown="value") is False
        assert db.update_user(999, username="missing") is False


class TestDatabaseIntegrity:
    def test_task_rejects_nonexistent_foreign_keys(self, db):
        task = Task(
            "Task",
            "Description",
            1,
            datetime.now(),
            project_id=999,
            assignee_id=999,
        )

        with pytest.raises(sqlite3.IntegrityError):
            db.add_task(task)

    def test_parent_records_cannot_be_deleted_while_referenced(self, db):
        project_id, user_id = seed_project_and_user(db)
        db.add_task(
            Task("Task", "Description", 1, datetime.now(), project_id, user_id)
        )

        with pytest.raises(sqlite3.IntegrityError):
            db.delete_project(project_id)
        with pytest.raises(sqlite3.IntegrityError):
            db.delete_user(user_id)

