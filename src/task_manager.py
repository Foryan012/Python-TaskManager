# src/task_manager.py
import json
import os
from datetime import datetime

class Task:
    """Модель отдельной задачи."""
    def __init__(self, title, category="Работа", priority=2, due_date="", completed=False):
        self.title = title
        self.category = category
        self.priority = priority          # 0 - низкий, 1 - средний, 2 - высокий
        self.due_date = due_date
        self.completed = completed
        self.created_at = datetime.now().isoformat()

    def to_dict(self):
        return {
            "title": self.title,
            "category": self.category,
            "priority": self.priority,
            "due_date": self.due_date,
            "completed": self.completed,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["title"], data["category"], data["priority"], data["due_date"], data["completed"])


class TaskManager:
    """Управляет списком задач, загрузкой и сохранением."""
    def __init__(self, filename="data/tasks.json"):
        self.filename = filename
        self.tasks = []
        self.load()

    def add_task(self, task):
        self.tasks.append(task)
        self.save()

    def delete_task(self, index):
        if 0 <= index < len(self.tasks):
            del self.tasks[index]
            self.save()

    def toggle_completed(self, index):
        if 0 <= index < len(self.tasks):
            self.tasks[index].completed = not self.tasks[index].completed
            self.save()

    def get_tasks(self, filter_completed=False):
        if filter_completed:
            return [t for t in self.tasks if t.completed]
        return [t for t in self.tasks if not t.completed]

    def get_all_tasks(self):
        return self.tasks

    def save(self):
        # Создаём папку, если её нет
        os.makedirs(os.path.dirname(self.filename), exist_ok=True)
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in self.tasks], f, ensure_ascii=False, indent=2)

    def load(self):
        if os.path.exists(self.filename):
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.tasks = [Task.from_dict(d) for d in data]
        else:
            # Если файла нет, создаём пример задачи
            sample = Task("Пример задачи", "Личное", 1, "2026-07-01")
            self.tasks.append(sample)
            self.save()