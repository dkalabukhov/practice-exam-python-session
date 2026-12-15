import tkinter as tk
from tkinter import ttk, messagebox

class ProjectView(ttk.Frame):
    def __init__(self, parent, project_controller) -> None:
        super().__init__(parent)
        self.project_controller = project_controller

    def create_widgets(self) -> None:
        pass

    def refresh_projects(self) -> None:
        pass

    def add_project(self) -> None:
        pass

    def delete_selected(self) -> None:
        pass
