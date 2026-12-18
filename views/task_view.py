
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

from controllers.task_controller import TaskController
from controllers.project_controller import ProjectController
from controllers.user_controller import UserController


class TaskView(ttk.Frame):
    PRIORITY_MAP = {
        "Высокий": 1,
        "Средний": 2,
        "Низкий": 3,
    }

    def __init__(
        self,
        parent,
        task_controller,
        project_controller,
        user_controller,
    ) -> None:
        super().__init__(parent)

        self.task_controller: TaskController = task_controller
        self.project_controller: ProjectController = project_controller
        self.user_controller: UserController = user_controller

        self._tasks_by_id = {}

        # Словари для преобразования названий в ID
        self.project_map = {}
        self.user_map = {}

        # Обратные словари для отображения названий по ID
        self.project_names = {}
        self.user_names = {}

        # Обратный словарь приоритетов
        self.priority_names = {
            value: name
            for name, value in self.PRIORITY_MAP.items()
        }

        self._create_variables()
        self.create_widgets()
        self.refresh_reference_data()
        self.refresh_tasks()

    def _create_variables(self) -> None:
        self.title_var = tk.StringVar()
        self.priority_var = tk.StringVar(value="Средний")
        self.status_var = tk.StringVar(value="pending")
        self.due_date_var = tk.StringVar()
        self.project_id_var = tk.StringVar()
        self.assignee_id_var = tk.StringVar()
        self.search_var = tk.StringVar()

    def _parse_date(self, date_string: str) -> datetime:
        formats = (
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%d.%m.%Y",
        )

        for date_format in formats:
            try:
                return datetime.strptime(
                    date_string.strip(),
                    date_format,
                )
            except ValueError:
                continue

        raise ValueError(
            "Некорректный формат даты. Используйте ДД-ММ-ГГГГ."
        )

    @staticmethod
    def _format_date(date_value) -> str:
        if isinstance(date_value, datetime):
            return date_value.strftime("%d-%m-%Y")

        return str(date_value) if date_value is not None else ""

    def _set_edit_mode(self, enabled: bool) -> None:
        if enabled:
            self.status_label.grid()
            self.status_combobox.grid()
        else:
            self.status_label.grid_remove()
            self.status_combobox.grid_remove()

    @staticmethod
    def _build_reference_maps(items, name_attribute):
        """
        Создаёт словари:
        отображаемое название -> ID
        ID -> отображаемое название
        """

        name_counts = {}

        for item in items:
            name = str(getattr(item, name_attribute))
            name_counts[name] = name_counts.get(name, 0) + 1

        item_map = {}
        reverse_map = {}

        for item in items:
            item_id = item.id
            name = str(getattr(item, name_attribute))

            if name_counts[name] > 1:
                display_name = f"{name} (ID: {item_id})"
            else:
                display_name = name

            item_map[display_name] = item_id
            reverse_map[item_id] = display_name

        return item_map, reverse_map

    def _get_priority_value(self) -> int:
        priority_name = self.priority_var.get()

        if priority_name not in self.PRIORITY_MAP:
            raise ValueError("Выберите приоритет.")

        return self.PRIORITY_MAP[priority_name]

    def _get_reference_ids(self):
        project_name = self.project_id_var.get()
        assignee_name = self.assignee_id_var.get()

        if project_name not in self.project_map:
            raise ValueError("Выберите проект.")

        if assignee_name not in self.user_map:
            raise ValueError("Выберите исполнителя.")

        project_id = self.project_map[project_name]
        assignee_id = self.user_map[assignee_name]

        return project_id, assignee_id

    def create_widgets(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # Форма задачи
        form = ttk.LabelFrame(
            self,
            text="Данные задачи",
            padding=10,
        )
        form.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=(10, 5),
        )

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        ttk.Label(form, text="Название:").grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=5,
        )

        ttk.Entry(
            form,
            textvariable=self.title_var,
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=5,
            pady=5,
        )

        ttk.Label(form, text="Приоритет:").grid(
            row=0,
            column=2,
            sticky="w",
            padx=5,
            pady=5,
        )

        self.priority_combobox = ttk.Combobox(
            form,
            textvariable=self.priority_var,
            values=list(self.PRIORITY_MAP.keys()),
            state="readonly",
            width=12,
        )

        self.priority_combobox.grid(
            row=0,
            column=3,
            sticky="w",
            padx=5,
            pady=5,
        )

        ttk.Label(form, text="Описание:").grid(
            row=1,
            column=0,
            sticky="nw",
            padx=5,
            pady=5,
        )

        self.description_text = tk.Text(
            form,
            height=4,
            width=40,
        )

        self.description_text.grid(
            row=1,
            column=1,
            columnspan=3,
            sticky="ew",
            padx=5,
            pady=5,
        )

        # Статус
        self.status_label = ttk.Label(
            form,
            text="Статус:",
        )

        self.status_label.grid(
            row=2,
            column=0,
            sticky="w",
            padx=5,
            pady=5,
        )

        self.status_combobox = ttk.Combobox(
            form,
            textvariable=self.status_var,
            values=(
                "pending",
                "in_progress",
                "completed",
            ),
            state="readonly",
            width=18,
        )

        self.status_combobox.grid(
            row=2,
            column=1,
            sticky="w",
            padx=5,
            pady=5,
        )

        # Срок выполнения
        ttk.Label(
            form,
            text="Срок (ДД-ММ-ГГГГ):",
        ).grid(
            row=2,
            column=2,
            sticky="w",
            padx=5,
            pady=5,
        )

        ttk.Entry(
            form,
            textvariable=self.due_date_var,
        ).grid(
            row=2,
            column=3,
            sticky="ew",
            padx=5,
            pady=5,
        )

        # Проект
        ttk.Label(
            form,
            text="Проект:",
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=5,
            pady=5,
        )

        self.project_combobox = ttk.Combobox(
            form,
            textvariable=self.project_id_var,
            state="readonly",
            width=25,
        )

        self.project_combobox.grid(
            row=3,
            column=1,
            sticky="ew",
            padx=5,
            pady=5,
        )

        # Исполнитель
        ttk.Label(
            form,
            text="Исполнитель:",
        ).grid(
            row=3,
            column=2,
            sticky="w",
            padx=5,
            pady=5,
        )

        self.assignee_combobox = ttk.Combobox(
            form,
            textvariable=self.assignee_id_var,
            state="readonly",
            width=25,
        )

        self.assignee_combobox.grid(
            row=3,
            column=3,
            sticky="ew",
            padx=5,
            pady=5,
        )

        # Кнопки формы
        form_buttons = ttk.Frame(form)

        form_buttons.grid(
            row=4,
            column=0,
            columnspan=4,
            sticky="e",
            pady=(8, 0),
        )

        ttk.Button(
            form_buttons,
            text="Добавить",
            command=self.add_task,
        ).pack(
            side=tk.LEFT,
            padx=4,
        )

        ttk.Button(
            form_buttons,
            text="Очистить",
            command=self.clear_form,
        ).pack(
            side=tk.LEFT,
            padx=4,
        )

        # Поиск
        filters = ttk.LabelFrame(
            self,
            text="Поиск и фильтрация",
            padding=10,
        )

        filters.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=10,
            pady=5,
        )

        filters.columnconfigure(1, weight=1)

        ttk.Label(
            filters,
            text="Поиск:",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
        )

        ttk.Entry(
            filters,
            textvariable=self.search_var,
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=5,
        )

        ttk.Button(
            filters,
            text="Применить",
            command=self.apply_filters,
        ).grid(
            row=0,
            column=2,
            padx=5,
        )

        ttk.Label(
            filters,
            text="Приоритет:",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=5,
        )

        self.priority_filter = ttk.Combobox(
            filters,
            values=(
                "Все",
                "Высокий",
                "Средний",
                "Низкий",
            ),
            state="readonly",
            width=15,
        )

        self.priority_filter.set("Все")

        self.priority_filter.grid(
            row=1,
            column=1,
            sticky="w",
            padx=5,
        )

        # Таблица задач
        table_frame = ttk.Frame(self)

        table_frame.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=10,
            pady=(5, 10),
        )

        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        columns = (
            "id",
            "title",
            "priority",
            "status",
            "due_date",
            "project_id",
            "assignee_id",
        )

        self.task_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )

        headings = {
            "id": "ID",
            "title": "Название",
            "priority": "Приоритет",
            "status": "Статус",
            "due_date": "Срок",
            "project_id": "Проект",
            "assignee_id": "Исполнитель",
        }

        widths = {
            "id": 55,
            "title": 220,
            "priority": 100,
            "status": 120,
            "due_date": 120,
            "project_id": 150,
            "assignee_id": 150,
        }

        for column in columns:
            self.task_table.heading(
                column,
                text=headings[column],
            )

            self.task_table.column(
                column,
                width=widths[column],
                anchor="w",
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.task_table.yview,
        )

        self.task_table.configure(
            yscrollcommand=scrollbar.set,
        )

        self.task_table.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        self.task_table.bind(
            "<<TreeviewSelect>>",
            self.on_task_select,
        )

        # Нижние кнопки
        bottom_buttons = ttk.Frame(self)

        bottom_buttons.grid(
            row=3,
            column=0,
            sticky="e",
            padx=10,
            pady=(0, 10),
        )

        ttk.Button(
            bottom_buttons,
            text="Изменить выбранную задачу",
            command=self.edit_selected,
        ).pack(
            side=tk.LEFT,
            padx=4,
        )

        ttk.Button(
            bottom_buttons,
            text="Удалить выбранную задачу",
            command=self.delete_selected,
        ).pack(
            side=tk.LEFT,
            padx=4,
        )

        self._set_edit_mode(False)

    def refresh_reference_data(self) -> None:
        try:
            projects = self.project_controller.get_all_projects()
            users = self.user_controller.get_all_users()

            self.project_map, self.project_names = (
                self._build_reference_maps(projects, "name")
            )

            self.user_map, self.user_names = (
                self._build_reference_maps(users, "username")
            )

            self.project_combobox["values"] = list(
                self.project_map.keys()
            )

            self.assignee_combobox["values"] = list(
                self.user_map.keys()
            )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось загрузить проекты и пользователей: {error}",
            )

    def _display_tasks(self, tasks) -> None:
        self.task_table.delete(
            *self.task_table.get_children()
        )

        self._tasks_by_id = {}

        for task in tasks:
            task_id = int(task.id)

            self._tasks_by_id[task_id] = task

            project_name = self.project_names.get(
                task.project_id,
                str(task.project_id)
                if task.project_id is not None
                else "",
            )

            assignee_name = self.user_names.get(
                task.assignee_id,
                str(task.assignee_id)
                if task.assignee_id is not None
                else "",
            )

            priority_name = self.priority_names.get(
                task.priority,
                str(task.priority),
            )

            self.task_table.insert(
                "",
                tk.END,
                iid=str(task_id),
                values=(
                    task.id,
                    task.title,
                    priority_name,
                    task.status,
                    self._format_date(task.due_date),
                    project_name,
                    assignee_name,
                ),
            )

    def refresh_tasks(self) -> None:
        try:
            tasks = self.task_controller.get_all_tasks()
            self._display_tasks(tasks)

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось загрузить задачи: {error}",
            )

    def on_task_select(self, _event=None) -> None:
        selected = self.task_table.selection()

        if not selected:
            return

        task_id = int(selected[0])
        task = self._tasks_by_id.get(task_id)

        if task is None:
            return

        self.title_var.set(task.title)

        self.priority_var.set(
            self.priority_names.get(task.priority, "")
        )

        self.status_var.set(task.status)

        self.due_date_var.set(
            self._format_date(task.due_date)
        )

        self.project_id_var.set(
            self.project_names.get(task.project_id, "")
        )

        self.assignee_id_var.set(
            self.user_names.get(task.assignee_id, "")
        )

        self.description_text.delete(
            "1.0",
            tk.END,
        )

        self.description_text.insert(
            "1.0",
            task.description or "",
        )

        self._set_edit_mode(True)

    def add_task(self) -> None:
        try:
            title = self.title_var.get().strip()

            description = self.description_text.get(
                "1.0",
                tk.END,
            ).strip()

            priority = self._get_priority_value()

            due_date = self._parse_date(
                self.due_date_var.get()
            )

            project_id, assignee_id = self._get_reference_ids()

            self.task_controller.add_task(
                title=title,
                description=description,
                priority=priority,
                due_date=due_date,
                project_id=project_id,
                assignee_id=assignee_id,
            )

            self.refresh_tasks()
            self.clear_form()

            messagebox.showinfo(
                "Успех",
                "Задача успешно добавлена",
            )

        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Ошибка",
                str(error),
            )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось добавить задачу: {error}",
            )

    def edit_selected(self) -> None:
        selected = self.task_table.selection()

        if not selected:
            messagebox.showwarning(
                "Ошибка",
                "Выберите задачу для редактирования",
            )
            return

        try:
            task_id = int(selected[0])

            title = self.title_var.get().strip()

            description = self.description_text.get(
                "1.0",
                tk.END,
            ).strip()

            priority = self._get_priority_value()
            status = self.status_var.get()

            due_date = self._parse_date(
                self.due_date_var.get()
            )

            project_id, assignee_id = self._get_reference_ids()

            self.task_controller.update_task(
                task_id=task_id,
                title=title,
                description=description,
                priority=priority,
                status=status,
                due_date=due_date,
                project_id=project_id,
                assignee_id=assignee_id,
            )

            self.refresh_tasks()
            self.clear_form()

            messagebox.showinfo(
                "Успех",
                "Задача успешно изменена",
            )

        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Ошибка",
                str(error),
            )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось изменить задачу: {error}",
            )

    def clear_form(self) -> None:
        self.title_var.set("")
        self.priority_var.set("Средний")
        self.status_var.set("pending")
        self.due_date_var.set("")
        self.project_id_var.set("")
        self.assignee_id_var.set("")

        self.description_text.delete(
            "1.0",
            tk.END,
        )

        self._set_edit_mode(False)

        selected = self.task_table.selection()

        if selected:
            self.task_table.selection_remove(*selected)

    def apply_filters(self) -> None:
        query = self.search_var.get().strip()
        priority_name = self.priority_filter.get()

        try:
            if query:
                tasks = self.task_controller.search_tasks(
                    query=query
                )
            else:
                tasks = self.task_controller.get_all_tasks()

            if priority_name != "Все":
                priority = self.PRIORITY_MAP[priority_name]

                tasks = [
                    task for task in tasks
                    if task.priority == priority
                ]

            self._display_tasks(tasks)

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось отфильтровать задачи: {error}",
            )

    def delete_selected(self) -> None:
        selected = self.task_table.selection()

        if not selected:
            messagebox.showwarning(
                "Ошибка",
                "Выберите задачу",
            )
            return

        task_id = int(selected[0])

        if not messagebox.askyesno(
            "Подтверждение",
            "Удалить выбранную задачу?",
        ):
            return

        try:
            self.task_controller.delete_task(
                task_id=task_id,
            )

            self.refresh_tasks()
            self.clear_form()

            messagebox.showinfo(
                "Успех",
                "Задача успешно удалена",
            )

        except Exception as error:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось удалить задачу: {error}",
            )

    
