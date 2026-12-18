import sqlite3
from models.task import Task
from models.project import Project
from models.user import User
from datetime import datetime


class DatabaseManager:
    def __init__(self, db_path="tasks.db") -> None:
        self.connection = sqlite3.connect(db_path)
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.row_factory = sqlite3.Row

    def _row_to_task(self, row) -> Task:
        task = Task(
            title=row["title"],
            description=row["description"],
            priority=row["priority"],
            due_date=datetime.fromisoformat(row["due_date"]),
            project_id=row["project_id"],
            assignee_id=row["assignee_id"],
        )

        task.id = row["id"]
        task.status = row["status"]

        return task

    def _row_to_project(self, row) -> Project:
        project = Project(
            row["name"],
            row["description"],
            datetime.fromisoformat(row["start_date"]),
            datetime.fromisoformat(row["end_date"]),
        )

        project.id = row["id"]
        project.status = row["status"]

        return project

    def _row_to_user(self, row) -> User:
        user = User(row["username"], row["email"], row["role"])

        user.id = row["id"]
        user.registration_date = datetime.fromisoformat(row["registration_date"])

        return user

    def close(self) -> None:
        self.connection.close()

    def create_tables(self) -> None:
        cursor = self.connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                email TEXT NOT NULL,
                role TEXT NOT NULL,
                registration_date TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                priority INTEGER NOT NULL,
                status TEXT NOT NULL,
                due_date TEXT NOT NULL,
                project_id INTEGER,
                assignee_id INTEGER,
                FOREIGN KEY (project_id) REFERENCES projects(id),
                FOREIGN KEY (assignee_id) REFERENCES users(id)
            )
        """)

        self.connection.commit()

    def add_task(self, task: Task) -> int:
        cursor = self.connection.cursor()

        data = task.to_dict()

        cursor.execute(
            """
            INSERT INTO tasks (
                title, description, priority, status,
                due_date, project_id, assignee_id
            )
            VALUES(?, ?, ?, ?, ?, ?, ?)        
        """,
            (
                data["title"],
                data["description"],
                data["priority"],
                data["status"],
                data["due_date"],
                data["project_id"],
                data["assignee_id"],
            ),
        )

        task_id = cursor.lastrowid
        if task_id is None:
            self.connection.rollback()
            raise RuntimeError("Не удалось получить ID добавленной задачи")

        task.id = task_id
        self.connection.commit()

        return task_id

    def get_task_by_id(self, task_id) -> Task | None:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT * FROM tasks
            WHERE id = ?
        """,
            (task_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return None

        return self._row_to_task(row)

    def get_all_tasks(self) -> list[Task]:
        cursor = self.connection.cursor()

        tasks = []

        cursor.execute("""
            SELECT * FROM tasks
        """)

        rows = cursor.fetchall()

        return [self._row_to_task(row) for row in rows]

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

        cursor = self.connection.cursor()

        keys = [f"{key} = ?" for key in kwargs]
        values = tuple(kwargs.values())

        cursor.execute(
            f"""
            UPDATE tasks
            SET {', '.join(keys)}
            WHERE id = ?
            """,
            (*values, task_id),
        )

        self.connection.commit()

        return cursor.rowcount > 0

    def delete_task(self, task_id) -> bool:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            DELETE FROM tasks
            WHERE id = ?
            """,
            (task_id,),
        )

        self.connection.commit()

        return cursor.rowcount > 0

    def search_tasks(self, query) -> list[Task]:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT * FROM tasks
            WHERE title LIKE ? OR description LIKE ?
        """,
            (f"%{query}%", f"%{query}%"),
        )

        rows = cursor.fetchall()

        return [self._row_to_task(task) for task in rows]

    def get_tasks_by_project(self, project_id) -> list[Task]:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT * FROM tasks
            WHERE project_id = ?
        """,
            (project_id,),
        )

        rows = cursor.fetchall()

        return [self._row_to_task(row) for row in rows]

    def get_tasks_by_user(self, user_id) -> list[Task]:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT * FROM tasks
            WHERE assignee_id = ?
        """,
            (user_id,),
        )

        rows = cursor.fetchall()

        return [self._row_to_task(row) for row in rows]

    def get_tasks_by_priority(self, priority: int) -> list[Task]:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM tasks
            WHERE priority = ?
            ORDER BY id
            """,
            (priority,),
        )

        rows = cursor.fetchall()

        return [self._row_to_task(row) for row in rows]

    def add_project(self, project: Project) -> int:
        cursor = self.connection.cursor()

        data = project.to_dict()

        cursor.execute(
            """
            INSERT INTO projects (name, description, start_date, end_date, status)
            VALUES (?, ?, ?, ?, ?)
        """,
            (
                data["name"],
                data["description"],
                data["start_date"],
                data["end_date"],
                data["status"],
            ),
        )

        project_id = cursor.lastrowid
        if project_id is None:
            self.connection.rollback()
            raise RuntimeError("Не удалось получить ID добавленного проекта")

        project.id = project_id
        self.connection.commit()

        return project_id

    def get_project_by_id(self, project_id) -> Project | None:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT * FROM projects
            WHERE id = ?
        """,
            (project_id,),
        )

        row = cursor.fetchone()

        if not row:
            return None

        project = self._row_to_project(row)

        return project

    def get_all_projects(self) -> list[Project]:
        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT * FROM projects
        """)

        rows = cursor.fetchall()

        return [self._row_to_project(row) for row in rows]

    def update_project(self, project_id, **kwargs) -> bool:
        allowed_fields = {
            "name",
            "description",
            "start_date",
            "end_date",
            "status",
        }

        if not kwargs or not kwargs.keys() <= allowed_fields:
            return False

        cursor = self.connection.cursor()

        keys = [f"{key} = ?" for key in kwargs]
        values = tuple(kwargs.values())

        cursor.execute(
            f"""
            UPDATE projects
            SET {', '.join(keys)}
            WHERE id = ?
            """,
            (*values, project_id),
        )

        self.connection.commit()

        return cursor.rowcount > 0

    def delete_project(self, project_id) -> bool:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            DELETE FROM projects
            WHERE id = ?
        """,
            (project_id,),
        )

        self.connection.commit()

        return cursor.rowcount > 0

    def add_user(self, user: User) -> int:
        cursor = self.connection.cursor()

        data = user.to_dict()

        cursor.execute(
            """
            INSERT INTO users (username, email, role, registration_date)
            VALUES (?, ?, ?, ?)
        """,
            (data["username"], data["email"], data["role"], data["registration_date"]),
        )

        user_id = cursor.lastrowid
        if user_id is None:
            self.connection.rollback()
            raise RuntimeError("Не удалось получить ID добавленного пользователя")

        user.id = user_id
        self.connection.commit()

        return user_id

    def get_user_by_id(self, user_id) -> User | None:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            SELECT * FROM users
            WHERE id = ?
        """,
            (user_id,),
        )

        row = cursor.fetchone()

        if not row:
            return None

        user = self._row_to_user(row)

        return user

    def get_all_users(self) -> list[User]:
        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT * FROM users
        """)

        rows = cursor.fetchall()

        return [self._row_to_user(row) for row in rows]

    def update_user(self, user_id, **kwargs) -> bool:
        allowed_fields = {"username", "email", "role"}

        if not kwargs or not kwargs.keys() <= allowed_fields:
            return False

        cursor = self.connection.cursor()

        keys = [f"{key} = ?" for key in kwargs]
        values = tuple(kwargs.values())

        cursor.execute(
            f"""
            UPDATE users
            SET {', '.join(keys)}
            WHERE id = ?
            """,
            (*values, user_id),
        )

        self.connection.commit()

        return cursor.rowcount > 0

    def delete_user(self, user_id) -> bool:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            DELETE FROM users    
            WHERE id = ?    
        """,
            (user_id,),
        )

        self.connection.commit()

        return cursor.rowcount > 0
