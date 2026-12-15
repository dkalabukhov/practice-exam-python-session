import tkinter as tk
from tkinter import ttk, messagebox

class TaskView(ttk.Frame):
    def __init__(self, parent, task_controller, project_controller, user_controller) -> None:
        super().__init__(parent)
        self.task_controller = task_controller
        self.project_controller = project_controller
        self.user_controller = user_controller

    def create_widgets(self) -> None:
        pass

    def refresh_tasks(self) -> None:
        pass

    def add_task(self) -> None:
        pass

    def delete_selected(self) -> None:
        pass
