import tkinter as tk
from tkinter import ttk, messagebox

class UserView(ttk.Frame):
    def __init__(self, parent, user_controller) -> None:
        super().__init__(parent)
        self.user_controller = user_controller

    def create_widgets(self) -> None:
        pass

    def refresh_users(self) -> None:
        pass

    def add_user(self) -> None:
        pass

    def delete_selected(self) -> None:
        pass
