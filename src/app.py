import customtkinter as ctk
import calendar
from datetime import date
from types import SimpleNamespace
 
# ── Theme Setup ────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
 
# Color tokens — matches the Schedulez brand
ACCENT   = "#00D4B6"
ACCENT_H = "#00B09A"
BG       = "#090D27"
SURFACE  = "#111437"
SURFACE2 = "#1A1F50"
TEXT     = "#DDE0F5"
MUTED    = "#6B71A8"
DANGER   = "#FF5674"

today = date.today()
saved_date = SimpleNamespace(
    current_day=today.day,
    current_month=today.month,
    current_year=today.year,
)
 
# ── Sidebar ────────────────────────────────────────────────────────────────────
class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, show_frame_callback):
        super().__init__(parent, width=210, fg_color=SURFACE, corner_radius=0)
        self.grid_propagate(False)
        self.show_frame = show_frame_callback
 
        ctk.CTkLabel(
            self, text="Schedulez",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=ACCENT
        ).pack(pady=(28, 4), padx=20, anchor="w")
 
        ctk.CTkLabel(
            self, text=date.today().strftime("%B %d, %Y"),
            font=ctk.CTkFont(size=11),
            text_color=MUTED
        ).pack(padx=20, anchor="w")
 
        ctk.CTkFrame(self, height=1, fg_color=SURFACE2).pack(fill="x", padx=16, pady=24)
 
        nav_items = [
            ("📅   Calendar",  "CalendarFrame"),
            ("📋   My Tasks",  "TasksFrame"),
            ("＋   Add Task",  "AddTaskFrame"),
        ]
 
        self.buttons = {}
        for label, frame_name in nav_items:
            btn = ctk.CTkButton(
                self, text=label,
                anchor="w",
                fg_color="transparent",
                text_color=TEXT,
                hover_color=SURFACE2,
                font=ctk.CTkFont(size=13),
                height=40,
                corner_radius=8,
                command=lambda f=frame_name: self.nav_to(f)
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.buttons[frame_name] = btn
 
        self.nav_to("CalendarFrame")
 
    def nav_to(self, frame_name):
        for name, btn in self.buttons.items():
            if name == frame_name:
                btn.configure(fg_color=SURFACE2, text_color=ACCENT)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT)
        self.show_frame(frame_name)
 
 
# ── Calendar Frame ─────────────────────────────────────────────────────────────
class CalendarFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.grid_columnconfigure(0, weight=1)
 
        today = date.today()

        self.current_year  = today.year
        self.current_month = today.month
        self.current_day   = today.day

        saved_date.current_year  = today.year
        saved_date.current_month = today.month
        saved_date.current_day   = today.day
 
        self._build(today)
 
    def _build(self, today):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(32, 0))
 
        self.month_label = ctk.CTkLabel(
            header,
            text=today.strftime("%B %Y"),
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=TEXT
        )
        self.month_label.pack(side="left")
 
        nav = ctk.CTkFrame(header, fg_color="transparent")
        nav.pack(side="right")
        ctk.CTkButton(
            nav, text="←", width=36,
            fg_color=SURFACE, hover_color=SURFACE2, text_color=TEXT,
            command=self.prev_month
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            nav, text="→", width=36,
            fg_color=SURFACE, hover_color=SURFACE2, text_color=TEXT,
            command=self.next_month
        ).pack(side="left")
 
        day_header = ctk.CTkFrame(self, fg_color="transparent")
        day_header.pack(fill="x", padx=32, pady=(24, 6))
        for day_name in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]:
            ctk.CTkLabel(
                day_header, text=day_name,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=MUTED
            ).pack(side="left", expand=True)
 
        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True, padx=32, pady=(0, 24))
 
        self._render_grid(today.year, today.month, today.day)

        self.task_list_frame = ctk.CTkScrollableFrame(
            self, fg_color=SURFACE, height=110, corner_radius=10
        )
        self.task_list_frame.pack(fill="x", padx=32, pady=(0, 20))
        self._display_task()
 
    def _render_grid(self, year, month, day):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
 
        weeks = calendar.monthcalendar(year, month)
 
        for week in weeks:
            row = ctk.CTkFrame(self.grid_frame, fg_color="transparent")
            row.pack(fill="x", pady=3)
 
            for day_num in week:
                if day_num == 0:
                    cell = ctk.CTkFrame(
                        row, width=64, height=58,
                        fg_color="transparent", corner_radius=10
                    )
                    cell.pack(side="left", expand=True, padx=3)
                    cell.pack_propagate(False)
                    continue

                is_selected = day_num == day 
                ctk.CTkButton(
                    row,
                    text=str(day_num),
                    width=64, height=58,
                    fg_color=ACCENT if is_selected else SURFACE,
                    hover_color=SURFACE2,
                    text_color=BG if is_selected else TEXT,
                    font=ctk.CTkFont(
                        size=14,
                        weight="bold" if is_selected else "normal"
                    ),
                    corner_radius=10,
                    command=lambda selected_day=day_num: self._update_day(selected_day)
                ).pack(side="left", expand=True, padx=3)
 
    def prev_month(self):
        self.current_month -= 1
        if self.current_month < 1:
            self.current_month = 12
            self.current_year -= 1
        self.current_day = -1
        self._update_month()
 
    def next_month(self):
        self.current_month += 1
        if self.current_month > 12:
            self.current_month = 1
            self.current_year += 1
        self.current_day = -1
        self._update_month()
 
    def _update_month(self):
        label = calendar.month_name[self.current_month] + " " + str(self.current_year)
        self.month_label.configure(text=label)
        selected_day = (
            saved_date.current_day
            if (self.current_year, self.current_month)
            == (saved_date.current_year, saved_date.current_month)
            else -1
        )
        self._render_grid(self.current_year, self.current_month, selected_day)
        self.current_day = selected_day
        self._display_task()

    def _update_day(self, day_num):
        self.current_day = day_num
        saved_date.current_year = self.current_year
        saved_date.current_month = self.current_month
        saved_date.current_day = day_num
        self._render_grid(self.current_year, self.current_month, self.current_day)
        self._display_task()

    def _display_task(self):
        for widget in self.task_list_frame.winfo_children():
            widget.destroy()

        if self.current_day < 1:
            title = "Select a day to see its tasks."
            matching_tasks = []
        else:
            selected_date = date(
                self.current_year, self.current_month, self.current_day
            )
            title = f"Tasks for {selected_date.strftime('%B %d, %Y')}"
            matching_tasks = []

        ctk.CTkLabel(
            self.task_list_frame,
            text=title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=TEXT,
            anchor="w",
        ).pack(fill="x", padx=12, pady=(8, 4))

        if self.current_day > 0 and not matching_tasks:
            ctk.CTkLabel(
                self.task_list_frame,
                text="Task data is not connected yet.",
                font=ctk.CTkFont(size=12),
                text_color=MUTED,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 8))
            return

        for task in matching_tasks:
            repeats, task_month, task_day, day_name, task_name, description = task
            due = f"Repeats weekly · {day_name}" if repeats else f"{task_month} {task_day}"
            ctk.CTkLabel(
                self.task_list_frame,
                text=f"{task_name} — {description} ({due})",
                font=ctk.CTkFont(size=12),
                text_color=ACCENT,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 6))
 
# ── Tasks Frame ────────────────────────────────────────────────────────────────
class TasksFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=BG, corner_radius=0)
 
        ctk.CTkLabel(
            self, text="My Tasks",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=32, pady=(32, 4))
 
        ctk.CTkLabel(
            self, text=date.today().strftime("%B %Y"),
            font=ctk.CTkFont(size=13),
            text_color=MUTED
        ).pack(anchor="w", padx=32, pady=(0, 20))
 
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=24, pady=(0, 16))
 
        self._show_empty()
 
    def _show_empty(self):
        ctk.CTkLabel(
            self.scroll,
            text="No tasks yet — add one from the sidebar!",
            font=ctk.CTkFont(size=14),
            text_color=MUTED
        ).pack(pady=60)
 
    def render_tasks(self, tasks):
        """Call this with list_of_tasks from calendar_view.py to populate the list."""
        for w in self.scroll.winfo_children():
            w.destroy()
 
        if not tasks:
            self._show_empty()
            return
 
        for task in tasks:
            self._task_card(task)
 
    def _task_card(self, task):
        # task format: [repeats, month, day, day_name, name, description]
        repeats, task_month, task_day, day_name, task_name, description = task
 
        card = ctk.CTkFrame(self.scroll, fg_color=SURFACE, corner_radius=12)
        card.pack(fill="x", pady=6, padx=4)
 
        bar = ctk.CTkFrame(card, width=4, fg_color=ACCENT, corner_radius=2)
        bar.pack(side="left", fill="y", padx=(12, 0), pady=10)
 
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=14, pady=14)
 
        ctk.CTkLabel(
            info, text=task_name,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=TEXT, anchor="w"
        ).pack(fill="x")
 
        ctk.CTkLabel(
            info, text=description,
            font=ctk.CTkFont(size=12),
            text_color=MUTED, anchor="w"
        ).pack(fill="x", pady=(3, 0))
 
        due = "Repeats weekly" if repeats else f"{task_month} {task_day} ({day_name})"
        ctk.CTkLabel(
            info, text=due,
            font=ctk.CTkFont(size=11),
            text_color=ACCENT, anchor="w"
        ).pack(fill="x", pady=(4, 0))
 
 
# ── Add Task Frame ─────────────────────────────────────────────────────────────
class AddTaskFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=BG, corner_radius=0)
 
        ctk.CTkLabel(
            self, text="Add a Task",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=32, pady=(32, 4))
 
        ctk.CTkLabel(
            self, text="Fill in the details below.",
            font=ctk.CTkFont(size=13),
            text_color=MUTED
        ).pack(anchor="w", padx=32, pady=(0, 24))
 
        form = ctk.CTkFrame(self, fg_color=SURFACE, corner_radius=16)
        form.pack(fill="x", padx=32)
 
        self._label(form, "Task Name")
        self.name_entry = ctk.CTkEntry(form, placeholder_text="e.g. Submit Lab Report", height=42)
        self.name_entry.pack(fill="x", padx=20, pady=(0, 4))
 
        self._label(form, "Description")
        self.desc_entry = ctk.CTkEntry(form, placeholder_text="e.g. Upload to Canvas by midnight", height=42)
        self.desc_entry.pack(fill="x", padx=20, pady=(0, 4))
 
        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=(0, 4))
 
        month_col = ctk.CTkFrame(row, fg_color="transparent")
        month_col.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self._label(month_col, "Month")
        months = list(calendar.month_name)[1:]
        self.month_var = ctk.StringVar(value=calendar.month_name[date.today().month])
        ctk.CTkOptionMenu(month_col, variable=self.month_var, values=months, height=42).pack(fill="x")
 
        day_col = ctk.CTkFrame(row, fg_color="transparent")
        day_col.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self._label(day_col, "Day")
        self.day_entry = ctk.CTkEntry(day_col, placeholder_text="e.g. 15", height=42)
        self.day_entry.pack(fill="x")
 
        toggle_row = ctk.CTkFrame(form, fg_color="transparent")
        toggle_row.pack(fill="x", padx=20, pady=(0, 20))
        ctk.CTkLabel(
            toggle_row, text="Repeats every week",
            font=ctk.CTkFont(size=13), text_color=TEXT
        ).pack(side="left")
        self.repeat_switch = ctk.CTkSwitch(
            toggle_row, text="", onvalue=True, offvalue=False,
            progress_color=ACCENT
        )
        self.repeat_switch.pack(side="right")
 
        ctk.CTkButton(
            self, text="Add Task",
            height=46,
            fg_color=ACCENT, hover_color=ACCENT_H,
            text_color=BG,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.submit
        ).pack(fill="x", padx=32, pady=(16, 8))
 
        self.status = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12))
        self.status.pack()
 
    def _label(self, parent, text):
        ctk.CTkLabel(
            parent, text=text,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=MUTED
        ).pack(anchor="w", pady=(16, 5))
 
    def submit(self):
        name    = self.name_entry.get().strip()
        desc    = self.desc_entry.get().strip()
        month   = self.month_var.get()
        day_str = self.day_entry.get().strip()
        repeats = self.repeat_switch.get()
 
        if not name:
            self.status.configure(text="Task name is required.", text_color=DANGER)
            return
        if not day_str.isdigit():
            self.status.configure(text="Day must be a number.", text_color=DANGER)
            return
 
        day = int(day_str)
 
        # TODO: wire this into storage.save_task() once Adrian's storage is ready
        print(f"[New Task] {name} | {desc} | {month} {day} | repeats={repeats}")
        
        self.name_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.day_entry.delete(0, "end")
        self.repeat_switch.deselect()
        self.status.configure(text=f'✓ "{name}" added!', text_color=ACCENT)
 
 
# ── Main App Window ────────────────────────────────────────────────────────────
class SchedulezApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Schedulez")
        self.geometry("960x620")
        self.minsize(800, 500)
        self.configure(fg_color=BG)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.frames = {}
        for Frame in (CalendarFrame, TasksFrame, AddTaskFrame):
            frame = Frame(self)
            self.frames[Frame.__name__] = frame
            frame.grid(row=0, column=1, sticky="nsew")

        Sidebar(self, self.show_frame).grid(row=0, column=0, sticky="nsew")

        self.show_frame("CalendarFrame")

    def show_frame(self, name):
        self.frames[name].tkraise()


if __name__ == "__main__":
    app = SchedulezApp()
    app.mainloop()
 