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

    def add_task(self, year, month, day, time, task_name, description):
        date = f"{year}-{month}-{day}"

        if date not in self.data:
            self.data[date] = []

        self.data[date].append({
            'time': time,
            'task name': task_name,
            'description': description
        })
        self.save_data()

    def get_tasks(self, year, month, day):
        date = f"{year}-{month}-{day}"
        return self.data.get(date, [])

    def delete_task(self, year, month, day, task_name):
        date = f"{year}-{month}-{day}"
        existing_data = self.data[date]

        try:
            for task in existing_data:
                if task['task name'] == task_name:
                    existing_data.remove(task)

                    if existing_data == []:
                        del self.data[date]

                    self.save_data()
        except KeyError:
            pass

#def main():
#    filename = 'storage.json'
#    store = S_data(filename)

#    while True:
#        print('1. add task')
#        print('2. get tasks')
#        print('3. delete task')
#        print('9. exit')
#        choice = input('Enter menu choice: ')

#        if choice == '1':
#            year = input("Enter year: ")
#            month = input("Enter month: ")
#            day = input("Enter day: ")
#            time = input("Enter time: ")
#            task_name = input("Enter current task: ")
#            description = input("Enter the description of the task: ")
#            store.add_task(year, month, day, time, task_name, description)

#        elif choice == "2":
#            year = input("Enter year: ")
#            month = input("Enter month: ")
#            day = input("Enter day: ")
#            print(store.get_tasks(year, month, day))

#        elif choice == "3":
#            year = input("Enter year: ")
#            month = input("Enter month: ")
#            day = input("Enter day: ")
#            task_name = input("Enter current task: ")
#            store.delete_task(year, month, day, task_name)

#        elif choice == '9':
#            break

#if __name__ == "__main__":
#    main()
