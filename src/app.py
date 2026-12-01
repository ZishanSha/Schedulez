import customtkinter as ctk
import calendar
import tkinter.messagebox as mb
import tkinter.simpledialog as sd
from datetime import date
import os

try:
    from .storage import S_data
except ImportError:
    from storage import S_data

# Try to import email reminders; degrade gracefully if unavailable.
try:
    from .notifications import send_reminder as _send_reminder
    HAS_NOTIFICATIONS = True
except ImportError:
    HAS_NOTIFICATIONS = False


# ── Theme ──────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

ACCENT   = "#00D4B6"
ACCENT_H = "#00B09A"
BG       = "#090D27"
SURFACE  = "#111437"
SURFACE2 = "#1A1F50"
TEXT     = "#DDE0F5"
MUTED    = "#6B71A8"
DANGER   = "#FF5674"

PRIORITY_COLOR = {
    "Low":    "#22C55E",
    "Medium": "#F59E0B",
    "High":   "#FF5674",
}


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

    def highlight(self, frame_name):
        """Update the active button highlight without triggering navigation."""
        for name, btn in self.buttons.items():
            if name == frame_name:
                btn.configure(fg_color=SURFACE2, text_color=ACCENT)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT)

    def nav_to(self, frame_name):
        self.highlight(frame_name)
        self.show_frame(frame_name)


# ── Calendar Frame ─────────────────────────────────────────────────────────────
class CalendarFrame(ctk.CTkFrame):
    def __init__(self, parent, storage, on_change):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.storage   = storage
        self.on_change = on_change
        self.grid_columnconfigure(0, weight=1)

        today = date.today()
        self.current_year  = today.year
        self.current_month = today.month
        self.current_day   = today.day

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
        ctk.CTkButton(nav, text="←", width=36, fg_color=SURFACE,
                      hover_color=SURFACE2, text_color=TEXT,
                      command=self.prev_month).pack(side="left", padx=4)
        ctk.CTkButton(nav, text="→", width=36, fg_color=SURFACE,
                      hover_color=SURFACE2, text_color=TEXT,
                      command=self.next_month).pack(side="left")

        day_header = ctk.CTkFrame(self, fg_color="transparent")
        day_header.pack(fill="x", padx=32, pady=(24, 6))
        for day_name in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]:
            ctk.CTkLabel(
                day_header, text=day_name,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=MUTED
            ).pack(side="left", expand=True)

        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True, padx=32, pady=(0, 10))
        self._render_grid(today.year, today.month, today.day)

        self.task_panel = ctk.CTkScrollableFrame(
            self, fg_color=SURFACE, height=120, corner_radius=10
        )
        self.task_panel.pack(fill="x", padx=32, pady=(0, 20))
        self._display_tasks()

    def _render_grid(self, year, month, selected_day):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        for week in calendar.monthcalendar(year, month):
            row = ctk.CTkFrame(self.grid_frame, fg_color="transparent")
            row.pack(fill="x", pady=3)

            for day_num in week:
                if day_num == 0:
                    cell = ctk.CTkFrame(row, width=64, height=58,
                                        fg_color="transparent", corner_radius=10)
                    cell.pack(side="left", expand=True, padx=3)
                    cell.pack_propagate(False)
                    continue

                is_selected = (day_num == selected_day)
                has_tasks   = len(self.storage.get_tasks(year, month, day_num)) > 0

                if is_selected:
                    cell_color  = ACCENT
                    hover_color = ACCENT_H
                    text_color  = BG
                elif has_tasks:
                    cell_color  = SURFACE2
                    hover_color = "#252B62"
                    text_color  = ACCENT
                else:
                    cell_color  = SURFACE
                    hover_color = SURFACE2
                    text_color  = TEXT

                ctk.CTkButton(
                    row,
                    text=str(day_num),
                    width=64, height=58,
                    fg_color=cell_color,
                    hover_color=hover_color,
                    text_color=text_color,
                    font=ctk.CTkFont(size=14, weight="bold" if is_selected else "normal"),
                    corner_radius=10,
                    command=lambda d=day_num: self._select_day(d)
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
        self.month_label.configure(
            text=calendar.month_name[self.current_month] + " " + str(self.current_year)
        )
        self._render_grid(self.current_year, self.current_month, self.current_day)
        self._display_tasks()

    def _select_day(self, day_num):
        self.current_day = day_num
        self._render_grid(self.current_year, self.current_month, self.current_day)
        self._display_tasks()

    def refresh(self):
        """Re-render grid dots and task panel after any storage change."""
        self._render_grid(self.current_year, self.current_month, self.current_day)
        self._display_tasks()

    def _display_tasks(self):
        for widget in self.task_panel.winfo_children():
            widget.destroy()

        if self.current_day < 1:
            ctk.CTkLabel(
                self.task_panel,
                text="Click a day to see its tasks.",
                font=ctk.CTkFont(size=13),
                text_color=MUTED,
                anchor="w"
            ).pack(fill="x", padx=12, pady=10)
            return

        selected = date(self.current_year, self.current_month, self.current_day)
        tasks    = self.storage.get_tasks(self.current_year, self.current_month, self.current_day)

        ctk.CTkLabel(
            self.task_panel,
            text=selected.strftime("%B %d, %Y"),
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=TEXT,
            anchor="w"
        ).pack(fill="x", padx=12, pady=(8, 4))

        if not tasks:
            ctk.CTkLabel(
                self.task_panel,
                text="No tasks for this day.",
                font=ctk.CTkFont(size=12),
                text_color=MUTED,
                anchor="w"
            ).pack(fill="x", padx=12, pady=(0, 8))
            return

        for task in tasks:
            task_name = task.get("task name", "")
            time_str  = task.get("time", "")
            desc      = task.get("description", "")
            completed = task.get("completed", False)
            priority  = task.get("priority", "Medium")
            recurring = task.get("recurring", False)
            p_color   = PRIORITY_COLOR.get(priority, ACCENT)

            row = ctk.CTkFrame(self.task_panel, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=2)

            # Done toggle
            done_sym = "✓" if completed else "○"
            done_clr = ACCENT if completed else MUTED
            ctk.CTkButton(
                row,
                text=done_sym, width=28, height=28,
                fg_color="transparent", hover_color=SURFACE2,
                text_color=done_clr, font=ctk.CTkFont(size=13),
                corner_radius=6,
                command=lambda y=self.current_year, m=self.current_month,
                               d=self.current_day, n=task_name: self._toggle_done(y, m, d, n)
            ).pack(side="left", padx=(0, 4))

            # Priority dot
            ctk.CTkFrame(row, width=7, height=7, fg_color=p_color,
                         corner_radius=4).pack(side="left", padx=(0, 6))

            # Task text
            line = task_name
            if time_str:
                line += f"  ·  {time_str}"
            if desc:
                line += f"  —  {desc}"
            if recurring:
                line += "  🔄"
            ctk.CTkLabel(
                row, text=line,
                font=ctk.CTkFont(size=12),
                text_color=MUTED if completed else TEXT,
                anchor="w"
            ).pack(side="left", fill="x", expand=True)

    def _toggle_done(self, year, month, day, task_name):
        self.storage.toggle_complete(year, month, day, task_name)
        self.on_change()


# ── Tasks Frame ────────────────────────────────────────────────────────────────
class TasksFrame(ctk.CTkFrame):
    def __init__(self, parent, storage, on_change, on_edit):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.storage   = storage
        self.on_change = on_change
        self.on_edit   = on_edit
        self._all_tasks = []  # cache for search filtering

        # ── header ────────────────────────────────────────────────────────────
        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.pack(fill="x", padx=32, pady=(32, 0))

        ctk.CTkLabel(
            header_row, text="My Tasks",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=TEXT
        ).pack(side="left")

        self.count_label = ctk.CTkLabel(
            header_row, text="",
            font=ctk.CTkFont(size=13),
            text_color=MUTED
        )
        self.count_label.pack(side="left", padx=(12, 0))

        # ── search bar ────────────────────────────────────────────────────────
        search_row = ctk.CTkFrame(self, fg_color="transparent")
        search_row.pack(fill="x", padx=32, pady=(12, 0))

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._apply_filter())
        ctk.CTkEntry(
            search_row,
            textvariable=self.search_var,
            placeholder_text="🔍  Search tasks by name, description, or priority…",
            height=38,
            border_color=SURFACE2,
            fg_color=SURFACE,
        ).pack(fill="x")

        # ── scrollable task list ──────────────────────────────────────────────
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=24, pady=(12, 16))

        self._show_empty()

    def _show_empty(self, message="No tasks yet — add one from the sidebar!"):
        for w in self.scroll.winfo_children():
            w.destroy()
        ctk.CTkLabel(
            self.scroll,
            text=message,
            font=ctk.CTkFont(size=14),
            text_color=MUTED
        ).pack(pady=60)

    def load_all(self):
        """Reload every task from storage and re-render."""
        self._all_tasks = []
        for date_key, task_list in sorted(self.storage.data.items()):
            if date_key == "_weekly":
                continue
            try:
                year, month, day = (int(x) for x in date_key.split("-"))
                for task in task_list:
                    self._all_tasks.append((year, month, day, task))
            except (ValueError, AttributeError):
                continue

        count = len(self._all_tasks)
        self.count_label.configure(
            text=f"({count} task{'s' if count != 1 else ''})"
        )
        self._apply_filter()

    def _apply_filter(self):
        """Re-render cards using the current search text."""
        query = self.search_var.get().strip().lower()
        for w in self.scroll.winfo_children():
            w.destroy()

        if not self._all_tasks:
            self._show_empty()
            return

        matches = []
        for year, month, day, task in self._all_tasks:
            if query:
                haystack = " ".join([
                    task.get("task name", ""),
                    task.get("description", ""),
                    task.get("priority", ""),
                ]).lower()
                if query not in haystack:
                    continue
            matches.append((year, month, day, task))

        if not matches:
            self._show_empty("No tasks match your search.")
            return

        for year, month, day, task in matches:
            self._task_card(year, month, day, task)

    def _task_card(self, year, month, day, task):
        task_name  = task.get("task name", "Untitled")
        description= task.get("description", "")
        time_str   = task.get("time", "")
        completed  = task.get("completed", False)
        priority   = task.get("priority", "Medium")
        recurring  = task.get("recurring", False)
        bar_color  = PRIORITY_COLOR.get(priority, ACCENT)

        try:
            d       = date(year, month, day)
            due_str = d.strftime("%B %d, %Y")
            if time_str:
                due_str += f"  ·  {time_str}"
        except ValueError:
            due_str = f"{year}-{month}-{day}"

        card = ctk.CTkFrame(self.scroll, fg_color=SURFACE, corner_radius=12)
        card.pack(fill="x", pady=6, padx=4)

        # ── Done toggle ────────────────────────────────────────────────────────
        done_sym = "✓" if completed else "○"
        done_clr = ACCENT if completed else MUTED
        ctk.CTkButton(
            card,
            text=done_sym, width=36, height=36,
            fg_color="transparent", hover_color=SURFACE2,
            text_color=done_clr, font=ctk.CTkFont(size=15),
            corner_radius=8,
            command=lambda y=year, m=month, d=day, n=task_name: self._toggle_done(y, m, d, n)
        ).pack(side="left", padx=(10, 0))

        # ── Priority bar ───────────────────────────────────────────────────────
        ctk.CTkFrame(card, width=4, fg_color=bar_color,
                     corner_radius=2).pack(side="left", fill="y", padx=(8, 0), pady=10)

        # ── Task info ──────────────────────────────────────────────────────────
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=14, pady=14)

        name_color = MUTED if completed else TEXT
        name_text  = task_name + ("  🔄" if recurring else "")
        ctk.CTkLabel(
            info, text=name_text,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=name_color, anchor="w"
        ).pack(fill="x")

        if description:
            ctk.CTkLabel(
                info, text=description,
                font=ctk.CTkFont(size=12),
                text_color=MUTED, anchor="w"
            ).pack(fill="x", pady=(3, 0))

        badge = f"{priority}  ·  {due_str}"
        ctk.CTkLabel(
            info, text=badge,
            font=ctk.CTkFont(size=11),
            text_color=bar_color, anchor="w"
        ).pack(fill="x", pady=(4, 0))

        # ── Action buttons ─────────────────────────────────────────────────────
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(side="right", padx=(0, 8))

        # Email reminder button
        ctk.CTkButton(
            btn_frame,
            text="📧", width=32, height=32,
            fg_color="transparent", hover_color=SURFACE2,
            text_color=MUTED, font=ctk.CTkFont(size=14),
            corner_radius=8,
            command=lambda n=task_name, ds=due_str: self._send_email(n, ds)
        ).pack(side="left", padx=2)

        # Edit button
        ctk.CTkButton(
            btn_frame,
            text="✎", width=32, height=32,
            fg_color="transparent", hover_color=SURFACE2,
            text_color=MUTED, font=ctk.CTkFont(size=14),
            corner_radius=8,
            command=lambda y=year, m=month, d=day, t=task: self.on_edit(y, m, d, t)
        ).pack(side="left", padx=2)

        # Delete button
        ctk.CTkButton(
            btn_frame,
            text="✕", width=32, height=32,
            fg_color="transparent", hover_color=DANGER,
            text_color=MUTED, font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=8,
            command=lambda y=year, m=month, d=day, n=task_name: self._confirm_delete(y, m, d, n)
        ).pack(side="left", padx=2)

    def _toggle_done(self, year, month, day, task_name):
        self.storage.toggle_complete(year, month, day, task_name)
        self.load_all()
        self.on_change()

    def _confirm_delete(self, year, month, day, task_name):
        """Ask before deleting — prevents accidental removals."""
        if not mb.askyesno(
            "Delete Task",
            f'Delete "{task_name}"?\nThis cannot be undone.',
            icon="warning"
        ):
            return
        self.storage.delete_task(year, month, day, task_name)
        self.load_all()
        self.on_change()

    def _send_email(self, task_name: str, due_str: str):
        """Prompt for an email address and send a reminder."""
        email = sd.askstring(
            "Send Reminder",
            f"Send reminder for \"{task_name}\" to:",
            parent=self
        )
        if not email or not email.strip():
            return

        if HAS_NOTIFICATIONS:
            ok = _send_reminder(email.strip(), task_name, due_str)
            if ok:
                mb.showinfo("Email Reminder", f"Reminder sent to {email.strip()}!")
            else:
                mb.showerror("Email Reminder",
                             "Failed to send. Check your internet connection.")
        else:
            mb.showinfo("Email Reminder",
                        "Notifications module unavailable.\n"
                        "Make sure smtplib/notifications.py is accessible.")


# ── Add Task Frame ─────────────────────────────────────────────────────────────
class AddTaskFrame(ctk.CTkFrame):
    def __init__(self, parent, storage, on_change=None, on_save_edit=None):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.storage      = storage
        self.on_change    = on_change
        self.on_save_edit = on_save_edit   # called after saving an edit → nav to My Tasks
        self._editing     = None           # (year, month_num, day, old_task_name) in edit mode

        self.page_title = ctk.CTkLabel(
            self, text="Add a Task",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=TEXT
        )
        self.page_title.pack(anchor="w", padx=32, pady=(32, 4))

        ctk.CTkLabel(
            self, text="Fill in the details below.",
            font=ctk.CTkFont(size=13),
            text_color=MUTED
        ).pack(anchor="w", padx=32, pady=(0, 24))

        form = ctk.CTkFrame(self, fg_color=SURFACE, corner_radius=16)
        form.pack(fill="x", padx=32)

        self._label(form, "Task Name")
        self.name_entry = ctk.CTkEntry(
            form, placeholder_text="e.g. Submit Lab Report", height=42
        )
        self.name_entry.pack(fill="x", padx=20, pady=(0, 4))

        self._label(form, "Description")
        self.desc_entry = ctk.CTkEntry(
            form, placeholder_text="e.g. Upload to Canvas by midnight", height=42
        )
        self.desc_entry.pack(fill="x", padx=20, pady=(0, 4))

        # ── Date row: Month | Day | Year | Time ───────────────────────────────
        date_row = ctk.CTkFrame(form, fg_color="transparent")
        date_row.pack(fill="x", padx=20, pady=(0, 4))

        month_col = ctk.CTkFrame(date_row, fg_color="transparent")
        month_col.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self._label(month_col, "Month")
        months = list(calendar.month_name)[1:]
        self.month_var = ctk.StringVar(value=calendar.month_name[date.today().month])
        ctk.CTkOptionMenu(
            month_col, variable=self.month_var, values=months, height=42
        ).pack(fill="x")

        day_col = ctk.CTkFrame(date_row, fg_color="transparent")
        day_col.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self._label(day_col, "Day")
        self.day_entry = ctk.CTkEntry(
            day_col, placeholder_text="e.g. 15", height=42
        )
        self.day_entry.pack(fill="x")

        year_col = ctk.CTkFrame(date_row, fg_color="transparent")
        year_col.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self._label(year_col, "Year")
        self.year_entry = ctk.CTkEntry(
            year_col, placeholder_text=str(date.today().year), height=42
        )
        self.year_entry.pack(fill="x")
        self.year_entry.insert(0, str(date.today().year))

        time_col = ctk.CTkFrame(date_row, fg_color="transparent")
        time_col.pack(side="left", fill="x", expand=True, padx=(0, 0))
        self._label(time_col, "Time (optional)")
        self.time_entry = ctk.CTkEntry(
            time_col, placeholder_text="e.g. 11:59 PM", height=42
        )
        self.time_entry.pack(fill="x")

        # ── Priority ──────────────────────────────────────────────────────────
        self._label(form, "Priority")
        self.priority_var = ctk.StringVar(value="Medium")
        ctk.CTkOptionMenu(
            form,
            variable=self.priority_var,
            values=["Low", "Medium", "High"],
            height=42,
            button_color=SURFACE2,
            fg_color=SURFACE2,
        ).pack(fill="x", padx=20, pady=(0, 8))

        # ── Repeat weekly toggle ──────────────────────────────────────────────
        recurring_row = ctk.CTkFrame(form, fg_color="transparent")
        recurring_row.pack(fill="x", padx=20, pady=(0, 20))

        self.recurring_switch = ctk.CTkSwitch(
            recurring_row,
            text="Repeat weekly  (shows on the same weekday every week)",
            font=ctk.CTkFont(size=12),
            text_color=MUTED,
            button_color=ACCENT,
            button_hover_color=ACCENT_H,
            progress_color=SURFACE2,
            onvalue=True,
            offvalue=False,
        )
        self.recurring_switch.pack(anchor="w")

        # ── Submit button ─────────────────────────────────────────────────────
        self.submit_btn = ctk.CTkButton(
            self, text="Add Task",
            height=46,
            fg_color=ACCENT, hover_color=ACCENT_H,
            text_color=BG,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.submit
        )
        self.submit_btn.pack(fill="x", padx=32, pady=(16, 8))

        self.status = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12))
        self.status.pack()

    def _label(self, parent, text):
        ctk.CTkLabel(
            parent, text=text,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=MUTED
        ).pack(anchor="w", pady=(16, 5))

    def _clear_form(self):
        self.name_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.day_entry.delete(0, "end")
        self.year_entry.delete(0, "end")
        self.year_entry.insert(0, str(date.today().year))
        self.time_entry.delete(0, "end")
        self.priority_var.set("Medium")
        self.month_var.set(calendar.month_name[date.today().month])
        self.recurring_switch.deselect()

    def load_for_edit(self, year, month_num, day, task):
        """Pre-fill the form to edit an existing task."""
        self._editing = (year, month_num, day, task.get("task name", ""))

        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, task.get("task name", ""))

        self.desc_entry.delete(0, "end")
        self.desc_entry.insert(0, task.get("description", ""))

        self.month_var.set(calendar.month_name[month_num])

        self.day_entry.delete(0, "end")
        self.day_entry.insert(0, str(day))

        self.year_entry.delete(0, "end")
        self.year_entry.insert(0, str(year))

        self.time_entry.delete(0, "end")
        self.time_entry.insert(0, task.get("time", ""))

        self.priority_var.set(task.get("priority", "Medium"))

        if task.get("recurring", False):
            self.recurring_switch.select()
        else:
            self.recurring_switch.deselect()

        self.page_title.configure(text="Edit Task")
        self.submit_btn.configure(text="Save Changes")
        self.status.configure(text="")

    def reset_to_add_mode(self):
        """Clear any edit state and reset form for adding a new task."""
        if self._editing:
            self._editing = None
            self._clear_form()
            self.page_title.configure(text="Add a Task")
            self.submit_btn.configure(text="Add Task")
            self.status.configure(text="")

    def submit(self):
        name      = self.name_entry.get().strip()
        desc      = self.desc_entry.get().strip()
        month     = self.month_var.get()
        day_str   = self.day_entry.get().strip()
        year_str  = self.year_entry.get().strip()
        time_str  = self.time_entry.get().strip()
        priority  = self.priority_var.get()
        recurring = bool(self.recurring_switch.get())

        # ── Validation ────────────────────────────────────────────────────────
        if not name:
            self.status.configure(text="Task name is required.", text_color=DANGER)
            return
        if not day_str.isdigit():
            self.status.configure(text="Day must be a number.", text_color=DANGER)
            return
        if not year_str.isdigit():
            self.status.configure(text="Year must be a number.", text_color=DANGER)
            return

        day       = int(day_str)
        year      = int(year_str)
        month_num = list(calendar.month_name).index(month)

        try:
            date(year, month_num, day)
        except ValueError:
            self.status.configure(
                text=f"{month} {day}, {year} is not a valid date.", text_color=DANGER
            )
            return

        # ── Edit mode ─────────────────────────────────────────────────────────
        if self._editing:
            old_year, old_month, old_day, old_name = self._editing

            # Carry over completed state from original task
            completed = False
            for t in self.storage.get_tasks(old_year, old_month, old_day):
                if t.get("task name") == old_name:
                    completed = t.get("completed", False)
                    break

            self.storage.delete_task(old_year, old_month, old_day, old_name)
            self.storage.add_task(year, month_num, day, time_str, name, desc,
                                  priority, recurring)
            if completed:
                self.storage.toggle_complete(year, month_num, day, name)

            self._editing = None
            self.page_title.configure(text="Add a Task")
            self.submit_btn.configure(text="Add Task")
            self._clear_form()
            self.status.configure(text="")

            if self.on_change:
                self.on_change()
            if self.on_save_edit:
                self.on_save_edit()   # navigate to My Tasks
            return

        # ── Add mode ──────────────────────────────────────────────────────────
        self.storage.add_task(year, month_num, day, time_str, name, desc,
                              priority, recurring)
        self.status.configure(text=f'✓ "{name}" added!', text_color=ACCENT)

        self._clear_form()

        if self.on_change:
            self.on_change()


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

        # Shared storage
        _dir = os.path.dirname(os.path.abspath(__file__))
        self.storage = S_data(os.path.join(_dir, "storage.json"))

        self.frames = {}

        cal_frame = CalendarFrame(self, self.storage, on_change=self._on_data_changed)
        self.frames["CalendarFrame"] = cal_frame
        cal_frame.grid(row=0, column=1, sticky="nsew")

        tasks_frame = TasksFrame(
            self, self.storage,
            on_change=self._on_data_changed,
            on_edit=self._open_edit
        )
        self.frames["TasksFrame"] = tasks_frame
        tasks_frame.grid(row=0, column=1, sticky="nsew")

        add_frame = AddTaskFrame(
            self, self.storage,
            on_change=self._on_data_changed,
            on_save_edit=self._after_edit_save
        )
        self.frames["AddTaskFrame"] = add_frame
        add_frame.grid(row=0, column=1, sticky="nsew")

        self.sidebar = Sidebar(self, self.show_frame)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.show_frame("CalendarFrame")

    def _on_data_changed(self):
        """Refresh calendar dots after any storage change."""
        self.frames["CalendarFrame"].refresh()

    def _after_edit_save(self):
        """Navigate to My Tasks after an edit is saved."""
        self.frames["TasksFrame"].load_all()
        self.sidebar.highlight("TasksFrame")
        self.frames["TasksFrame"].tkraise()

    def _open_edit(self, year, month_num, day, task):
        """Navigate to Add Task with the form pre-filled for editing."""
        self.frames["AddTaskFrame"].load_for_edit(year, month_num, day, task)
        self.sidebar.highlight("AddTaskFrame")
        self.frames["AddTaskFrame"].tkraise()

    def show_frame(self, name):
        if name == "TasksFrame":
            self.frames["TasksFrame"].load_all()
        elif name == "AddTaskFrame":
            # Navigating here via sidebar always resets to Add mode
            self.frames["AddTaskFrame"].reset_to_add_mode()
        self.frames[name].tkraise()


if __name__ == "__main__":
    app = SchedulezApp()
    app.mainloop()