#!/usr/bin/env python3
"""Точка входа приложения управления задачами."""

from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from controllers.project_controller import ProjectController
from controllers.task_controller import TaskController
from controllers.user_controller import UserController
from database.database_manager import DatabaseManager
from views.main_window import MainWindow


def main() -> None:
    """Инициализировать базу данных и запустить GUI."""
    database_path = Path(__file__).resolve().parent / "database" / "library.db"
    db_manager = DatabaseManager(str(database_path))

    try:
        db_manager.create_tables()

        task_controller = TaskController(db_manager)
        project_controller = ProjectController(db_manager)
        user_controller = UserController(db_manager)

        root = MainWindow(
            task_controller=task_controller,
            project_controller=project_controller,
            user_controller=user_controller,
        )
        root.mainloop()
    except Exception as error:
        print(f"Ошибка запуска приложения: {error}")
        try:
            messagebox.showerror("Ошибка", f"Ошибка запуска приложения: {error}")
        except tk.TclError:
            pass
        raise
    finally:
        db_manager.close()


if __name__ == "__main__":
    main()
