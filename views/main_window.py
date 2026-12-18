# Главное окно приложения согласно README.md

import tkinter as tk
from tkinter import ttk

from views.task_view import TaskView
from views.project_view import ProjectView
from views.user_view import UserView


class MainWindow(tk.Tk):
    def __init__(
        self,
        task_controller,
        project_controller,
        user_controller
    ) -> None:
        super().__init__()

        self.title("Система управления задачами")
        self.geometry("1000x700")
        self.minsize(800, 500)

        # Создаём меню
        self._create_menu()

        # Создаём вкладки
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Создаём представления
        self.task_view = TaskView(
            task_controller=task_controller,
            project_controller=project_controller,
            user_controller=user_controller,
            parent=self.notebook)
        self.project_view = ProjectView(
            parent=self.notebook,
            project_controller=project_controller,
            task_controller=task_controller
        )
        self.user_view = UserView(
            parent=self.notebook,
            user_controller=user_controller,
        )

        # Добавляем вкладки
        self.notebook.add(self.task_view, text="Задачи")
        self.notebook.add(self.project_view, text="Проекты")
        self.notebook.add(self.user_view, text="Пользователи")

    def _create_menu(self):
        menu_bar = tk.Menu(self)

        # Меню приложения
        app_menu = tk.Menu(menu_bar, tearoff=0)
        app_menu.add_command(label="Выход", command=self.destroy)

        menu_bar.add_cascade(label="Файл", menu=app_menu)

        self.config(menu=menu_bar)
