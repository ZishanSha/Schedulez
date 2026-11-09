import json


class S_data:
    def __init__(self, filename):
        self.filename = filename
        self.data = {}

        try:
            with open(self.filename, 'r') as file:
                self.data = json.load(file)
        except FileNotFoundError:
            pass

    def save_data(self):
        with open(self.filename, 'w') as file:
            json.dump(self.data, file, indent=2)

    def add_task(self, year, month, day, time, task_name, description, priority="Medium"):
        date_key = f"{year}-{month}-{day}"

        if date_key not in self.data:
            self.data[date_key] = []

        self.data[date_key].append({
            'time': time,
            'task name': task_name,
            'description': description,
            'priority': priority,
            'completed': False,
        })
        self.save_data()

    def get_tasks(self, year, month, day):
        date_key = f"{year}-{month}-{day}"
        return self.data.get(date_key, [])

    def toggle_complete(self, year, month, day, task_name):
        date_key = f"{year}-{month}-{day}"
        if date_key not in self.data:
            return
        for task in self.data[date_key]:
            if task.get('task name') == task_name:
                task['completed'] = not task.get('completed', False)
                break
        self.save_data()

    def update_task(self, year, month, day, old_name, new_fields):
        """Replace all fields of a task identified by date + old name."""
        date_key = f"{year}-{month}-{day}"
        if date_key not in self.data:
            return
        for task in self.data[date_key]:
            if task.get('task name') == old_name:
                task.update(new_fields)
                break
        self.save_data()

    def delete_task(self, year, month, day, task_name):
        date_key = f"{year}-{month}-{day}"
        if date_key not in self.data:
            return

        self.data[date_key] = [
            t for t in self.data[date_key]
            if t.get('task name') != task_name
        ]

        if not self.data[date_key]:
            del self.data[date_key]

        self.save_data()