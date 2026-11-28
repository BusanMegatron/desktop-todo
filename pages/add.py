import customtkinter as ctk

import logic
import storage
from pages.base import Page

ERROR_COLOR = ("#c92a2a", "#ff6b6b")
OK_COLOR = ("#2b8a3e", "#69db7c")


class AddPage(Page):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self, text="Добавить задачу", font=ctk.CTkFont(size=28, weight="bold")
        ).grid(row=0, column=0, padx=24, pady=(24, 16), sticky="w")

        ctk.CTkLabel(self, text="Название").grid(row=1, column=0, padx=24, sticky="w")
        self.title_entry = ctk.CTkEntry(
            self, placeholder_text="Что нужно сделать?", height=40
        )
        self.title_entry.grid(row=2, column=0, padx=24, pady=(4, 12), sticky="ew")

        ctk.CTkLabel(self, text="Срок").grid(row=3, column=0, padx=24, sticky="w")
        self.deadline_entry = ctk.CTkEntry(
            self, placeholder_text="ДД.ММ.ГГГГ (необязательно)", height=40, width=260
        )
        self.deadline_entry.grid(row=4, column=0, padx=24, pady=(4, 12), sticky="w")

        ctk.CTkButton(
            self, text="Добавить", height=40, command=self.add_task
        ).grid(row=5, column=0, padx=24, pady=8, sticky="w")

        self.status = ctk.CTkLabel(self, text="")
        self.status.grid(row=6, column=0, padx=24, pady=8, sticky="w")

        for entry in (self.title_entry, self.deadline_entry):
            entry.bind("<Return>", lambda event: self.add_task())

    def on_show(self):
        self.status.configure(text="")
        self.title_entry.focus_set()

    def _show_status(self, text, error):
        self.status.configure(text=text, text_color=ERROR_COLOR if error else OK_COLOR)

    def add_task(self):
        title = self.title_entry.get().strip()
        if not title:
            self._show_status("Введи название задачи", error=True)
            return
        try:
            deadline = logic.parse_deadline(self.deadline_entry.get())
        except ValueError:
            self._show_status(
                "Срок должен быть в формате ДД.ММ.ГГГГ, например 25.11.2026",
                error=True,
            )
            return

        tasks = storage.load_tasks()
        tasks.append(logic.new_task(tasks, title, deadline))
        storage.save_tasks(tasks)

        self.title_entry.delete(0, "end")
        self.deadline_entry.delete(0, "end")
        self._show_status(f"Задача «{title}» добавлена", error=False)
        self.title_entry.focus_set()
