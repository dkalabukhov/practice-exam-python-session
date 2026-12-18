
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
        user_controller,
    ) -> None:
        super().__init__()

        self.title("Система управления задачами")
        self.geometry("1000x700")
        self.minsize(800, 500)

        self.task_controller = task_controller
        self.project_controller = project_controller
        self.user_controller = user_controller

        self._create_menu()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.task_view = TaskView(
            parent=self.notebook,
            task_controller=self.task_controller,
            project_controller=self.project_controller,
            user_controller=self.user_controller,
        )

        self.project_view = ProjectView(
            parent=self.notebook,
            project_controller=self.project_controller,
            task_controller=self.task_controller,
        )

        self.user_view = UserView(
            parent=self.notebook,
            user_controller=self.user_controller,
        )

        self.notebook.add(self.task_view, text="Задачи")
        self.notebook.add(self.project_view, text="Проекты")
        self.notebook.add(self.user_view, text="Пользователи")

        self.notebook.bind(
            "<<NotebookTabChanged>>",
            self._on_tab_changed,
        )

    def _create_menu(self) -> None:
        menu_bar = tk.Menu(self)

        app_menu = tk.Menu(menu_bar, tearoff=0)
        app_menu.add_command(
            label="Выход",
            command=self.destroy,
        )

        menu_bar.add_cascade(
            label="Файл",
            menu=app_menu,
        )

        self.config(menu=menu_bar)

    def _on_tab_changed(self, event=None) -> None:
        selected_tab = self.notebook.select()

        if not selected_tab:
            return

        selected_widget = self.notebook.nametowidget(
            selected_tab
        )

        if selected_widget == self.task_view:
            self.task_view.refresh_reference_data()
