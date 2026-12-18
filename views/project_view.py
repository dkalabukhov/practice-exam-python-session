import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class ProjectView(ttk.Frame):
    DATE_FORMAT = "%d-%m-%Y"

    def __init__(
        self,
        parent,
        project_controller,
        task_controller,
    ) -> None:
        super().__init__(parent)

        self.project_controller = project_controller
        self.task_controller = task_controller

        self.selected_project_id = None

        self.create_widgets()
        self.refresh_projects()

    def create_widgets(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        # Форма проекта
        form_frame = ttk.LabelFrame(
            self,
            text="Информация о проекте",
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

        ttk.Label(form_frame, text="Название:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )

        self.name_entry = ttk.Entry(form_frame)
        self.name_entry.grid(
            row=0, column=1, padx=5, pady=5, sticky="ew"
        )

        ttk.Label(form_frame, text="Описание:").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )

        self.description_entry = ttk.Entry(form_frame)
        self.description_entry.grid(
            row=1, column=1, padx=5, pady=5, sticky="ew"
        )

        ttk.Label(form_frame, text="Дата начала:").grid(
            row=2, column=0, padx=5, pady=5, sticky="w"
        )

        self.start_date_entry = ttk.Entry(form_frame)
        self.start_date_entry.grid(
            row=2, column=1, padx=5, pady=5, sticky="ew"
        )

        ttk.Label(form_frame, text="Дата окончания:").grid(
            row=3, column=0, padx=5, pady=5, sticky="w"
        )

        self.end_date_entry = ttk.Entry(form_frame)
        self.end_date_entry.grid(
            row=3, column=1, padx=5, pady=5, sticky="ew"
        )

        ttk.Label(
            form_frame,
            text="Формат даты: ДД-ММ-ГГГГ",
        ).grid(
            row=4,
            column=0,
            columnspan=2,
            padx=5,
            pady=5,
            sticky="w",
        )

        ttk.Button(
            form_frame,
            text="Добавить проект",
            command=self.add_project,
        ).grid(
            row=5,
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
            row=5,
            column=1,
            padx=5,
            pady=5,
            sticky="ew",
        )

        # Список проектов
        projects_frame = ttk.LabelFrame(
            self,
            text="Список проектов",
            padding=10,
        )
        projects_frame.grid(
            row=1,
            column=0,
            padx=10,
            pady=10,
            sticky="nsew",
        )

        projects_frame.columnconfigure(0, weight=1)

        columns = (
            "id",
            "name",
            "start_date",
            "end_date",
            "progress",
        )

        self.projects_tree = ttk.Treeview(
            projects_frame,
            columns=columns,
            show="headings",
            height=6,
        )

        self.projects_tree.heading("id", text="ID")
        self.projects_tree.heading("name", text="Название")
        self.projects_tree.heading("start_date", text="Дата начала")
        self.projects_tree.heading("end_date", text="Дата окончания")
        self.projects_tree.heading("progress", text="Прогресс")

        self.projects_tree.column("id", width=50, anchor="center")
        self.projects_tree.column("name", width=200)
        self.projects_tree.column("start_date", width=120, anchor="center")
        self.projects_tree.column("end_date", width=120, anchor="center")
        self.projects_tree.column("progress", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(
            projects_frame,
            orient="vertical",
            command=self.projects_tree.yview,
        )

        self.projects_tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.projects_tree.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        self.projects_tree.bind(
            "<<TreeviewSelect>>",
            self.on_project_select,
        )

        # Прогресс проекта
        progress_frame = ttk.LabelFrame(
            self,
            text="Прогресс выполнения",
            padding=10,
        )
        progress_frame.grid(
            row=2,
            column=0,
            padx=10,
            pady=5,
            sticky="ew",
        )

        self.progress_bar = ttk.Progressbar(
            progress_frame,
            orient="horizontal",
            mode="determinate",
            maximum=100,
        )
        self.progress_bar.pack(
            fill="x",
            padx=5,
            pady=5,
        )

        self.progress_label = ttk.Label(
            progress_frame,
            text="Прогресс: 0%",
        )
        self.progress_label.pack(
            anchor="w",
            padx=5,
        )

        # Задачи выбранного проекта
        tasks_frame = ttk.LabelFrame(
            self,
            text="Задачи проекта",
            padding=10,
        )
        tasks_frame.grid(
            row=3,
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
            "status",
            "due_date",
            "assignee_id",
        )

        self.tasks_tree = ttk.Treeview(
            tasks_frame,
            columns=task_columns,
            show="headings",
            height=6,
        )

        self.tasks_tree.heading("id", text="ID")
        self.tasks_tree.heading("title", text="Название")
        self.tasks_tree.heading("status", text="Статус")
        self.tasks_tree.heading("due_date", text="Срок")
        self.tasks_tree.heading("assignee_id", text="Исполнитель")

        self.tasks_tree.column("id", width=50, anchor="center")
        self.tasks_tree.column("title", width=200)
        self.tasks_tree.column("status", width=120, anchor="center")
        self.tasks_tree.column("due_date", width=120, anchor="center")
        self.tasks_tree.column("assignee_id", width=100, anchor="center")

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

        # Кнопки управления проектами
        buttons_frame = ttk.Frame(self)
        buttons_frame.grid(
            row=4,
            column=0,
            padx=10,
            pady=10,
            sticky="w",
        )

        ttk.Button(
            buttons_frame,
            text="Изменить выбранный проект",
            command=self.edit_project,
        ).grid(
            row=0,
            column=0,
            padx=5,
        )

        ttk.Button(
            buttons_frame,
            text="Удалить выбранный проект",
            command=self.delete_selected,
        ).grid(
            row=0,
            column=1,
            padx=5,
        )

    def _parse_date(self, date_string: str) -> datetime:
        try:
            return datetime.strptime(
                date_string.strip(),
                self.DATE_FORMAT,
            )
        except ValueError:
            raise ValueError(
                "Некорректная дата. Используйте формат ДД-ММ-ГГГГ."
            )

    def _get_form_data(self):
        name = self.name_entry.get().strip()
        description = self.description_entry.get().strip()

        if not name:
            raise ValueError("Введите название проекта.")

        start_date = self._parse_date(
            self.start_date_entry.get()
        )

        end_date = self._parse_date(
            self.end_date_entry.get()
        )

        if start_date >= end_date:
            raise ValueError(
                "Дата начала должна быть раньше даты окончания."
            )

        return {
            "name": name,
            "description": description,
            "start_date": start_date,
            "end_date": end_date,
        }

    def refresh_projects(self) -> None:
        for item in self.projects_tree.get_children():
            self.projects_tree.delete(item)

        try:
            projects = self.project_controller.get_all_projects()

            for project in projects:
                progress = self._calculate_progress(project.id)

                self.projects_tree.insert(
                    "",
                    "end",
                    values=(
                        project.id,
                        project.name,
                        project.start_date.strftime(self.DATE_FORMAT),
                        project.end_date.strftime(self.DATE_FORMAT),
                        f"{progress:.1f}%",
                    ),
                )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось загрузить проекты: {error}",
            )

    def refresh_project_tasks(self, project_id: int) -> None:
        for item in self.tasks_tree.get_children():
            self.tasks_tree.delete(item)

        tasks = self.task_controller.get_tasks_by_project(
            project_id=project_id
        )

        for task in tasks:
            due_date = (
                task.due_date.strftime(self.DATE_FORMAT)
                if task.due_date
                else ""
            )

            self.tasks_tree.insert(
                "",
                "end",
                values=(
                    task.id,
                    task.title,
                    task.status,
                    due_date,
                    task.assignee_id or "",
                ),
            )

    def _calculate_progress(self, project_id: int) -> float:
        # ProjectController.get_project_progress()
        # возвращает процент незавершённых задач.
        unfinished_progress = (
            self.project_controller.get_project_progress(
                project_id=project_id
            )
        )

        return 100.0 - unfinished_progress

    def add_project(self) -> None:
        try:
            project_data = self._get_form_data()

            self.project_controller.add_project(
                **project_data
            )

            messagebox.showinfo(
                "Успех",
                "Проект успешно добавлен.",
            )

            self.clear_form()
            self.refresh_projects()

        except ValueError as error:
            messagebox.showwarning(
                "Ошибка",
                str(error),
            )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось добавить проект: {error}",
            )

    def edit_project(self) -> None:
        if self.selected_project_id is None:
            messagebox.showwarning(
                "Внимание",
                "Выберите проект для изменения.",
            )
            return

        try:
            project_data = self._get_form_data()

            updated = self.project_controller.update_project(
                project_id=self.selected_project_id,
                **project_data,
            )

            if not updated:
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось изменить проект.",
                )
                return

            messagebox.showinfo(
                "Успех",
                "Проект успешно изменён.",
            )

            self.clear_form()
            self.refresh_projects()

        except ValueError as error:
            messagebox.showwarning(
                "Ошибка",
                str(error),
            )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось изменить проект: {error}",
            )

    def delete_selected(self) -> None:
        if self.selected_project_id is None:
            messagebox.showwarning(
                "Внимание",
                "Выберите проект для удаления.",
            )
            return

        confirm = messagebox.askyesno(
            "Подтверждение",
            "Вы действительно хотите удалить выбранный проект?",
        )

        if not confirm:
            return

        try:
            deleted = self.project_controller.delete_project(
                project_id=self.selected_project_id
            )

            if not deleted:
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось удалить проект.",
                )
                return

            messagebox.showinfo(
                "Успех",
                "Проект успешно удалён.",
            )

            self.clear_form()
            self.refresh_projects()

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось удалить проект: {error}",
            )

    def on_project_select(self, event=None) -> None:
        selection = self.projects_tree.selection()

        if not selection:
            return

        selected_item = self.projects_tree.item(selection[0])
        values = selected_item["values"]

        project_id = int(values[0])

        try:
            project = self.project_controller.get_project(
                project_id=project_id
            )

            if project is None:
                return

            self.selected_project_id = project.id

            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, project.name)

            self.description_entry.delete(0, tk.END)
            self.description_entry.insert(
                0,
                project.description,
            )

            self.start_date_entry.delete(0, tk.END)
            self.start_date_entry.insert(
                0,
                project.start_date.strftime(self.DATE_FORMAT),
            )

            self.end_date_entry.delete(0, tk.END)
            self.end_date_entry.insert(
                0,
                project.end_date.strftime(self.DATE_FORMAT),
            )

            progress = self._calculate_progress(project.id)

            self.progress_bar["value"] = progress
            self.progress_label.config(
                text=f"Прогресс: {progress:.1f}%"
            )

            self.refresh_project_tasks(project.id)

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось загрузить проект: {error}",
            )

    def clear_form(self) -> None:
        self.selected_project_id = None

        self.name_entry.delete(0, tk.END)
        self.description_entry.delete(0, tk.END)
        self.start_date_entry.delete(0, tk.END)
        self.end_date_entry.delete(0, tk.END)

        self.progress_bar["value"] = 0
        self.progress_label.config(
            text="Прогресс: 0%"
        )

        for item in self.tasks_tree.get_children():
            self.tasks_tree.delete(item)

        selection = self.projects_tree.selection()

        if selection:
            self.projects_tree.selection_remove(selection)