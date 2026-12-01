# Schedulez

A desktop schedule management app built with Python and CustomTkinter for CPSC 362 — Software Engineering.

Schedulez lets you add, view, edit, and track tasks on a visual calendar. Tasks persist across sessions via local JSON storage, support priority levels and weekly recurrence, and can be sent as email reminders.

---

## Team

| Name | Role |
|------|------|
| Zishan Shaikh | Frontend & UI |
| Adrian | Backend & Storage |
| Henry | Testing & Integration |

---

## Features

- **Calendar view** — browse months, click any day to see its tasks; days with tasks are highlighted
- **My Tasks** — scrollable list of all tasks with live search/filter
- **Add Task** — form with task name, description, date (month/day/year), optional time, and priority
- **Priority levels** — Low (green), Medium (amber), High (red) color-coded bars and badges
- **Mark as done** — toggle ○ / ✓ on any task; completed tasks gray out and persist across sessions
- **Edit tasks** — pencil button pre-fills the form; saving navigates back to My Tasks automatically
- **Delete with confirmation** — ✕ button asks "are you sure?" before removing
- **Weekly recurring tasks** — toggle "Repeat weekly" to show a task on the same weekday every week (🔄 badge)
- **Time-sorted tasks** — tasks within a day are automatically sorted earliest → latest
- **Email reminders** — 📧 button on each task card sends a reminder to any email address
- **Persistent storage** — all tasks saved to `src/storage.json` automatically

---

## Getting Started

### Requirements

- Python 3.10 or higher
- `customtkinter` (see `requirements.txt`)

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the app

```bash
python main.py
```

On **Windows** (PowerShell):
```powershell
cd C:\Users\<your-name>\Schedulez; python main.py
```

On **macOS / Linux**:
```bash
cd ~/Schedulez && python3 main.py
```

> **Linux note:** if you see `_tkinter` errors, install the system Tk package:
> ```bash
> sudo apt install python3-tk
> ```

---

## Project Structure

```
Schedulez/
├── main.py                  # Entry point
├── requirements.txt
├── README.md
└── src/
    ├── app.py               # All GUI frames (Calendar, Tasks, Add Task)
    ├── storage.py           # S_data — JSON persistence layer
    ├── notifications.py     # Email reminder helper (send_reminder)
    ├── models.py            # Shared data models (Adrian)
    ├── calendar_view.py     # Terminal calendar utility (Henry)
    └── storage.json         # Auto-created on first run
```

---

## How Tasks Are Stored

Tasks are saved in `src/storage.json` keyed by `"YEAR-MONTH-DAY"`:

```json
{
  "2026-12-5": [
    {
      "time": "11:59 PM",
      "task name": "Submit Lab Report",
      "description": "Upload to Canvas",
      "priority": "High",
      "completed": false,
      "recurring": false
    }
  ],
  "_weekly": [
    {
      "task name": "Team Standup",
      "weekday": 0,
      "priority": "Low",
      "recurring": true
    }
  ]
}
```

Weekly recurring tasks are stored under the `_weekly` key and shown automatically on every future occurrence of that weekday.

---

## Email Reminders

Email reminders use the Gmail SMTP credentials in `src/notifications.py`. To use your own account, update `_SENDER` and `_PASSWORD` in that file. The password should be a [Gmail App Password](https://support.google.com/accounts/answer/185833), not your regular account password.

---

## Course

**CPSC 362 — Software Engineering**  
California State University, Fullerton