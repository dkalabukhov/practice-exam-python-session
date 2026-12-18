
import tkinter as tk
from tkinter import ttk, messagebox

from models.user import User


class UserView(ttk.Frame):
    def __init__(self, parent, user_controller) -> None:
        super().__init__(parent)

        self.user_controller = user_controller
        self.selected_user_id = None

        self.create_widgets()
        self.refresh_users()

    def create_widgets(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # Форма пользователя
        form_frame = ttk.LabelFrame(
            self,
            text="Информация о пользователе",
            padding=10,
        )
        form_frame.grid(
            row=0,
            column=0,
            padx=10,
            pady=10,
            sticky="ew",
        )

        form_frame.columnconfigure(1, weight=1)

        ttk.Label(form_frame, text="Имя пользователя:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )

        self.username_entry = ttk.Entry(form_frame)
        self.username_entry.grid(
            row=0,
            column=1,
            padx=5,
            pady=5,
            sticky="ew",
        )

        ttk.Label(form_frame, text="Email:").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )

        self.email_entry = ttk.Entry(form_frame)
        self.email_entry.grid(
            row=1,
            column=1,
            padx=5,
            pady=5,
            sticky="ew",
        )

        ttk.Label(form_frame, text="Роль:").grid(
            row=2, column=0, padx=5, pady=5, sticky="w"
        )

        self.role_combobox = ttk.Combobox(
            form_frame,
            values=sorted(User.AVAILABLE_ROLES),
            state="readonly",
        )
        self.role_combobox.grid(
            row=2,
            column=1,
            padx=5,
            pady=5,
            sticky="ew",
        )

        ttk.Button(
            form_frame,
            text="Добавить пользователя",
            command=self.add_user,
        ).grid(
            row=3,
            column=0,
            padx=5,
            pady=5,
            sticky="ew",
        )

        ttk.Button(
            form_frame,
            text="Очистить",
            command=self.clear_form,
        ).grid(
            row=3,
            column=1,
            padx=5,
            pady=5,
            sticky="ew",
        )

        # Список пользователей
        users_frame = ttk.LabelFrame(
            self,
            text="Список пользователей",
            padding=10,
        )
        users_frame.grid(
            row=1,
            column=0,
            padx=10,
            pady=10,
            sticky="ew",
        )

        users_frame.columnconfigure(0, weight=1)

        columns = (
            "id",
            "username",
            "email",
            "role",
            "registration_date",
        )

        self.users_tree = ttk.Treeview(
            users_frame,
            columns=columns,
            show="headings",
            height=6,
        )

        self.users_tree.heading("id", text="ID")
        self.users_tree.heading(
            "username",
            text="Имя пользователя",
        )
        self.users_tree.heading("email", text="Email")
        self.users_tree.heading("role", text="Роль")
        self.users_tree.heading(
            "registration_date",
            text="Дата регистрации",
        )

        self.users_tree.column(
            "id",
            width=50,
            anchor="center",
        )
        self.users_tree.column("username", width=150)
        self.users_tree.column("email", width=200)
        self.users_tree.column(
            "role",
            width=100,
            anchor="center",
        )
        self.users_tree.column(
            "registration_date",
            width=150,
            anchor="center",
        )

        scrollbar = ttk.Scrollbar(
            users_frame,
            orient="vertical",
            command=self.users_tree.yview,
        )

        self.users_tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.users_tree.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        self.users_tree.bind(
            "<<TreeviewSelect>>",
            self.on_user_select,
        )

        # Задачи пользователя
        tasks_frame = ttk.LabelFrame(
            self,
            text="Задачи пользователя",
            padding=10,
        )
        tasks_frame.grid(
            row=2,
            column=0,
            padx=10,
            pady=10,
            sticky="nsew",
        )

        tasks_frame.columnconfigure(0, weight=1)
        tasks_frame.rowconfigure(0, weight=1)

        task_columns = (
            "id",
            "title",
            "priority",
            "status",
            "due_date",
            "project_id",
        )

        self.tasks_tree = ttk.Treeview(
            tasks_frame,
            columns=task_columns,
            show="headings",
            height=6,
        )

        self.tasks_tree.heading("id", text="ID")
        self.tasks_tree.heading("title", text="Название")
        self.tasks_tree.heading("priority", text="Приоритет")
        self.tasks_tree.heading("status", text="Статус")
        self.tasks_tree.heading("due_date", text="Срок")
        self.tasks_tree.heading(
            "project_id",
            text="ID проекта",
        )

        self.tasks_tree.column(
            "id",
            width=50,
            anchor="center",
        )
        self.tasks_tree.column("title", width=200)
        self.tasks_tree.column(
            "priority",
            width=100,
            anchor="center",
        )
        self.tasks_tree.column(
            "status",
            width=120,
            anchor="center",
        )
        self.tasks_tree.column(
            "due_date",
            width=120,
            anchor="center",
        )
        self.tasks_tree.column(
            "project_id",
            width=100,
            anchor="center",
        )

        tasks_scrollbar = ttk.Scrollbar(
            tasks_frame,
            orient="vertical",
            command=self.tasks_tree.yview,
        )

        self.tasks_tree.configure(
            yscrollcommand=tasks_scrollbar.set
        )

        self.tasks_tree.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        tasks_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        # Кнопки управления пользователями
        buttons_frame = ttk.Frame(self)
        buttons_frame.grid(
            row=3,
            column=0,
            padx=10,
            pady=10,
            sticky="w",
        )

        ttk.Button(
            buttons_frame,
            text="Изменить выбранного пользователя",
            command=self.edit_user,
        ).grid(
            row=0,
            column=0,
            padx=5,
        )

        ttk.Button(
            buttons_frame,
            text="Удалить выбранного пользователя",
            command=self.delete_selected,
        ).grid(
            row=0,
            column=1,
            padx=5,
        )

    @staticmethod
    def _format_date(value) -> str:
        if value is None:
            return ""

        if hasattr(value, "strftime"):
            return value.strftime("%d-%m-%Y")

        return str(value)

    def _get_form_data(self) -> dict:
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        role = self.role_combobox.get()

        if not username:
            raise ValueError("Введите имя пользователя.")

        if not email:
            raise ValueError("Введите email.")

        if not role:
            raise ValueError("Выберите роль пользователя.")

        return {
            "username": username,
            "email": email,
            "role": role,
        }

    def refresh_users(self) -> None:
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)

        try:
            users = self.user_controller.get_all_users()

            for user in users:
                self.users_tree.insert(
                    "",
                    "end",
                    values=(
                        user.id,
                        user.username,
                        user.email,
                        user.role,
                        self._format_date(user.registration_date),
                    ),
                )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось загрузить пользователей: {error}",
            )

    def refresh_user_tasks(self, user_id: int) -> None:
        for item in self.tasks_tree.get_children():
            self.tasks_tree.delete(item)

        tasks = self.user_controller.get_user_tasks(
            user_id=user_id
        )

        for task in tasks:
            self.tasks_tree.insert(
                "",
                "end",
                values=(
                    task.id,
                    task.title,
                    task.priority,
                    task.status,
                    self._format_date(task.due_date),
                    task.project_id or "",
                ),
            )

    def add_user(self) -> None:
        try:
            user_data = self._get_form_data()

            self.user_controller.add_user(**user_data)

            messagebox.showinfo(
                "Успех",
                "Пользователь успешно добавлен.",
            )

            self.clear_form()
            self.refresh_users()

        except ValueError as error:
            messagebox.showwarning(
                "Ошибка",
                str(error),
            )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось добавить пользователя: {error}",
            )

    def edit_user(self) -> None:
        if self.selected_user_id is None:
            messagebox.showwarning(
                "Внимание",
                "Выберите пользователя для изменения.",
            )
            return

        try:
            user_data = self._get_form_data()

            updated = self.user_controller.update_user(
                user_id=self.selected_user_id,
                **user_data,
            )

            if not updated:
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось изменить пользователя.",
                )
                return

            messagebox.showinfo(
                "Успех",
                "Пользователь успешно изменён.",
            )

            self.clear_form()
            self.refresh_users()

        except ValueError as error:
            messagebox.showwarning(
                "Ошибка",
                str(error),
            )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось изменить пользователя: {error}",
            )

    def delete_selected(self) -> None:
        if self.selected_user_id is None:
            messagebox.showwarning(
                "Внимание",
                "Выберите пользователя для удаления.",
            )
            return

        confirm = messagebox.askyesno(
            "Подтверждение",
            "Вы действительно хотите удалить выбранного пользователя?",
        )

        if not confirm:
            return

        try:
            deleted = self.user_controller.delete_user(
                user_id=self.selected_user_id
            )

            if not deleted:
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось удалить пользователя.",
                )
                return

            messagebox.showinfo(
                "Успех",
                "Пользователь успешно удалён.",
            )

            self.clear_form()
            self.refresh_users()

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось удалить пользователя: {error}",
            )

    def on_user_select(self, event=None) -> None:
        selection = self.users_tree.selection()

        if not selection:
            return

        values = self.users_tree.item(
            selection[0],
            "values",
        )

        user_id = int(values[0])

        try:
            user = self.user_controller.get_user(
                user_id=user_id
            )

            if user is None:
                return

            self.selected_user_id = user.id

            self.username_entry.delete(0, tk.END)
            self.username_entry.insert(
                0,
                user.username,
            )

            self.email_entry.delete(0, tk.END)
            self.email_entry.insert(
                0,
                user.email,
            )

            self.role_combobox.set(user.role)

            self.refresh_user_tasks(user.id)

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось загрузить пользователя: {error}",
            )

    def clear_form(self) -> None:
        self.selected_user_id = None

        self.username_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.role_combobox.set("")

        for item in self.tasks_tree.get_children():
            self.tasks_tree.delete(item)

        selection = self.users_tree.selection()

        if selection:
            self.users_tree.selection_remove(selection)
