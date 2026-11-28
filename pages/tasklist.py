from tkinter import messagebox

import customtkinter as ctk

import logic
import storage
from pages.base import Page

NORMAL_COLOR = ("gray10", "gray90")
DONE_COLOR = ("gray50", "gray60")
OVERDUE_COLOR = ("#c92a2a", "#ff6b6b")


class TaskListPage(Page):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self, text="Список задач", font=ctk.CTkFont(size=28, weight="bold")
        ).grid(row=0, column=0, padx=24, pady=(24, 12), sticky="w")

        self.rows = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.rows.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="nsew")
        self.rows.grid_columnconfigure(0, weight=1)

    def on_show(self):
        self.refresh()

    def refresh(self):
        """Стираем все строки и рисуем заново по данным из файла."""
        for widget in self.rows.winfo_children():
            widget.destroy()

        # Сортируем только для показа. Действия ищут задачу по id, не по месту.
        tasks = sorted(storage.load_tasks(), key=logic.sort_key)
        if not tasks:
            ctk.CTkLabel(
                self.rows,
                text="Задач пока нет. Добавь первую на странице «Добавить задачу»",
                font=ctk.CTkFont(size=16),
            ).grid(row=0, column=0, pady=40)
            return
        for index, task in enumerate(tasks):
            self._build_row(index, task)

    def _build_row(self, index, task):
        overdue = logic.is_overdue(task)
        if overdue:
            color = OVERDUE_COLOR
        elif task["done"]:
            color = DONE_COLOR
        else:
            color = NORMAL_COLOR

        row = ctk.CTkFrame(self.rows)
        row.grid(row=index, column=0, padx=4, pady=4, sticky="ew")
        row.grid_columnconfigure(0, weight=1)

        checkbox = ctk.CTkCheckBox(
            row,
            text=task["title"],
            text_color=color,
            command=lambda tid=task["id"]: self.toggle(tid),
        )
        if task["done"]:
            checkbox.select()
        checkbox.grid(row=0, column=0, padx=12, pady=10, sticky="w")

        due_text = ""
        if task["deadline"]:
            due_text = f"до {logic.format_deadline(task['deadline'])}"
        if overdue:
            due_text += "  ·  просрочено"
        ctk.CTkLabel(row, text=due_text, text_color=color).grid(
            row=0, column=1, padx=8
        )

        ctk.CTkButton(
            row,
            text="Удалить",
            width=80,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray40"),
            text_color=NORMAL_COLOR,
            command=lambda tid=task["id"], title=task["title"]: self.delete(tid, title),
        ).grid(row=0, column=2, padx=12)

    def _refresh_soon(self):
        # Не перерисовываем прямо внутри обработчика нажатия: виджет, на который
        # нажали, исчез бы посреди собственного обработчика.
        self.after(10, self.refresh)

    def toggle(self, task_id):
        tasks = storage.load_tasks()
        task = logic.find_task(tasks, task_id)
        if task is None:
            return
        task["done"] = not task["done"]
        storage.save_tasks(tasks)
        self._refresh_soon()

    def delete(self, task_id, title):
        if not messagebox.askyesno("Удалить задачу", f"Удалить «{title}»?"):
            return
        tasks = [t for t in storage.load_tasks() if t["id"] != task_id]
        storage.save_tasks(tasks)
        self._refresh_soon()
