import json
from datetime import date as _date, datetime as _datetime


class S_data:
    """
    JSON-backed task storage.

    Regular tasks are stored under  "YEAR-MONTH-DAY" keys.
    Weekly recurring tasks are ALSO mirrored in a special "_weekly" list
    keyed by weekday (0=Mon … 6=Sun) so they appear automatically on every
    future occurrence of that weekday.
    """

    def __init__(self, filename):
        self.filename = filename
        self.data = {}
        try:
            with open(self.filename, "r") as fh:
                self.data = json.load(fh)
        except (FileNotFoundError, json.JSONDecodeError):
            pass  # fresh install — start with empty dict

    # ── persistence ────────────────────────────────────────────────────────────

    def save_data(self):
        with open(self.filename, "w") as fh:
            json.dump(self.data, fh, indent=2)

    # ── helpers ────────────────────────────────────────────────────────────────

    @staticmethod
    def _time_sort_key(time_str: str) -> str:
        """Return a 24-hr "HH:MM" string for sorting; no-time tasks sort last."""
        if not time_str:
            return "99:99"
        for fmt in ["%I:%M %p", "%I:%M%p", "%H:%M", "%I %p", "%I:%M"]:
            try:
                return _datetime.strptime(time_str.strip(), fmt).strftime("%H:%M")
            except ValueError:
                continue
        return time_str  # fallback: lexicographic

    # ── task CRUD ──────────────────────────────────────────────────────────────

    def add_task(self, year, month, day, time, task_name, description,
                 priority="Medium", recurring=False):
        """Add a task; if recurring=True, also mirror it in _weekly."""
        date_key = f"{year}-{month}-{day}"
        if date_key not in self.data:
            self.data[date_key] = []

        task = {
            "time":        time,
            "task name":   task_name,
            "description": description,
            "priority":    priority,
            "completed":   False,
            "recurring":   recurring,
        }
        self.data[date_key].append(task)

        if recurring:
            try:
                weekday = _date(int(year), int(month), int(day)).weekday()
            except ValueError:
                weekday = None
            if weekday is not None:
                self.data.setdefault("_weekly", [])
                # Remove any existing weekly entry with the same name so we
                # don't duplicate on re-add after edit.
                self.data["_weekly"] = [
                    t for t in self.data["_weekly"]
                    if t.get("task name") != task_name
                ]
                self.data["_weekly"].append({
                    "time":        time,
                    "task name":   task_name,
                    "description": description,
                    "priority":    priority,
                    "completed":   False,
                    "recurring":   True,
                    "weekday":     weekday,
                })

        self.save_data()

    def get_tasks(self, year, month, day):
        """
        Return tasks for a specific date, merged with any weekly recurring
        tasks whose weekday matches, sorted by time.
        """
        date_key = f"{year}-{month}-{day}"
        tasks = list(self.data.get(date_key, []))

        # Merge in weekly recurring tasks that match this weekday
        try:
            weekday = _date(int(year), int(month), int(day)).weekday()
            existing_names = {t.get("task name") for t in tasks}
            for t in self.data.get("_weekly", []):
                if (t.get("weekday") == weekday
                        and t.get("task name") not in existing_names):
                    tasks.append(t)
        except (ValueError, TypeError):
            pass

        tasks.sort(key=lambda t: self._time_sort_key(t.get("time", "")))
        return tasks

    def toggle_complete(self, year, month, day, task_name):
        date_key = f"{year}-{month}-{day}"
        if date_key not in self.data:
            return
        for task in self.data[date_key]:
            if task.get("task name") == task_name:
                task["completed"] = not task.get("completed", False)
                break
        self.save_data()

    def update_task(self, year, month, day, old_name, new_fields):
        """Merge new_fields into the task identified by date + old_name."""
        date_key = f"{year}-{month}-{day}"
        if date_key not in self.data:
            return
        for task in self.data[date_key]:
            if task.get("task name") == old_name:
                task.update(new_fields)
                break
        self.save_data()

    def delete_task(self, year, month, day, task_name):
        """Delete a task from its date bucket and from _weekly if recurring."""
        date_key = f"{year}-{month}-{day}"
        if date_key not in self.data:
            return

        self.data[date_key] = [
            t for t in self.data[date_key]
            if t.get("task name") != task_name
        ]
        if not self.data[date_key]:
            del self.data[date_key]

        # Also scrub from the weekly list
        if "_weekly" in self.data:
            self.data["_weekly"] = [
                t for t in self.data["_weekly"]
                if t.get("task name") != task_name
            ]

        self.save_data()