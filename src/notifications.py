"""
notifications.py — email reminders for Schedulez
Adrian's email notification module, refactored for use from app.py.

Usage:
    from .notifications import send_reminder
    ok = send_reminder("user@example.com", "Submit Lab Report", "December 5, 2026")
"""

import smtplib
from email.message import EmailMessage

# ── Sender credentials (Gmail App Password) ───────────────────────────────────
_SENDER   = "totallyrea616@gmail.com"
_PASSWORD = "wvvckenltserjxbc"


def send_reminder(to_email: str, task_name: str, due_str: str = "") -> bool:
    """
    Send a task reminder email.

    Parameters
    ----------
    to_email  : recipient address
    task_name : name of the task to remind about
    due_str   : optional human-readable due date/time string

    Returns
    -------
    True  — email sent successfully
    False — failed (network error, bad credentials, etc.)
    """
    msg = EmailMessage()
    msg["Subject"] = f"Schedulez Reminder: {task_name}"
    msg["From"]    = _SENDER
    msg["To"]      = to_email

    body = f"Hi,\n\nThis is a reminder for your task: {task_name}"
    if due_str:
        body += f"\nDue: {due_str}"
    body += "\n\n— Schedulez"
    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(_SENDER, _PASSWORD)
            smtp.send_message(msg)
        return True
    except Exception:
        return False


# ── standalone test ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_to = input("Send test to: ").strip()
    ok = send_reminder(test_to, "Test Task", "Today")
    print("Sent!" if ok else "Failed — check credentials or connection.")