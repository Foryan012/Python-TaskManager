# src/gui.py
import tkinter as tk
from tkinter import ttk, messagebox
from task_manager import TaskManager, Task

class TaskMasterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TaskMaster")
        self.root.geometry("360x640")
        self.root.minsize(320, 580)
        self.root.maxsize(400, 700)
        self.root.resizable(True, True)

        # Цветовая схема Windows 11
        self.bg_color = "#f2f2f2"
        self.card_color = "#ffffff"
        self.accent_color = "#0078D4"
        self.accent_hover = "#106EBE"
        self.text_primary = "#000000"
        self.text_secondary = "#666666"
        self.border_color = "#e0e0e0"

        self.root.configure(bg=self.bg_color)

        self.manager = TaskManager()
        self.current_filter = "active"

        self.setup_styles()
        self.build_ui()
        self.refresh_task_list()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # Общие настройки
        style.configure("TFrame", background=self.bg_color)
        style.configure("TLabel", background=self.bg_color, font=("Segoe UI", 9), foreground=self.text_secondary)
        style.configure("TLabelframe", background=self.bg_color, font=("Segoe UI", 10, "bold"))
        style.configure("TLabelframe.Label", background=self.bg_color, font=("Segoe UI", 10, "bold"))

        # Treeview
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=26, background="white", foreground="black", fieldbackground="white")
        style.map("Treeview", background=[("selected", self.accent_color)])
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#e8e8e8", foreground="black")
        style.map("Treeview.Heading", background=[("active", "#d0d0d0")])

    def build_ui(self):
        # Заголовок
        header = tk.Frame(self.root, bg=self.bg_color)
        header.pack(fill=tk.X, padx=20, pady=(15, 5))
        tk.Label(header, text="📋 TaskMaster", font=("Segoe UI", 22, "bold"), bg=self.bg_color, fg=self.text_primary).pack(anchor=tk.CENTER)
        tk.Label(header, text="Умный планировщик", font=("Segoe UI", 10), bg=self.bg_color, fg=self.text_secondary).pack(anchor=tk.CENTER)

        # Фильтры (карточка)
        filter_card = tk.Frame(self.root, bg=self.card_color, relief=tk.FLAT, bd=0)
        filter_card.pack(fill=tk.X, padx=20, pady=(10, 5))
        self.filter_buttons = {}
        for mode, label in [("active", "Активные"), ("completed", "Выполненные"), ("all", "Все")]:
            btn = tk.Button(filter_card, text=label, font=("Segoe UI", 9),
                            command=lambda m=mode: self.set_filter(m),
                            relief=tk.FLAT, padx=8, pady=3,
                            bg="#f0f0f0", fg=self.text_primary,
                            activebackground="#e0e0e0", activeforeground=self.text_primary)
            btn.pack(side=tk.LEFT, padx=2, expand=True, fill=tk.X)
            self.filter_buttons[mode] = btn
        self.update_filter_buttons()

        # Карточка добавления задачи
        add_card = tk.Frame(self.root, bg=self.card_color, relief=tk.FLAT, bd=0)
        add_card.pack(fill=tk.X, padx=20, pady=8)

        # Поля ввода
        tk.Label(add_card, text="Название", font=("Segoe UI", 9), bg=self.card_color, fg=self.text_secondary, anchor=tk.W).pack(fill=tk.X, pady=(0,2))
        self.title_entry = tk.Entry(add_card, font=("Segoe UI", 10), relief=tk.FLAT, bd=0,
                                    highlightthickness=1, highlightcolor=self.accent_color, highlightbackground=self.border_color)
        self.title_entry.pack(fill=tk.X, pady=(0,8))

        # Две колонки: категория и приоритет
        row1 = tk.Frame(add_card, bg=self.card_color)
        row1.pack(fill=tk.X, pady=(0,5))
        tk.Label(row1, text="Категория", font=("Segoe UI", 9), bg=self.card_color, fg=self.text_secondary).pack(side=tk.LEFT)
        self.category_combo = ttk.Combobox(row1, values=["Работа", "Личное", "Учёба", "Другое"], width=12,
                                           font=("Segoe UI", 10), state="readonly")
        self.category_combo.set("Работа")
        self.category_combo.pack(side=tk.RIGHT)

        row2 = tk.Frame(add_card, bg=self.card_color)
        row2.pack(fill=tk.X, pady=(0,5))
        tk.Label(row2, text="Приоритет", font=("Segoe UI", 9), bg=self.card_color, fg=self.text_secondary).pack(side=tk.LEFT)
        self.priority_combo = ttk.Combobox(row2, values=["Низкий", "Средний", "Высокий"], width=12,
                                           font=("Segoe UI", 10), state="readonly")
        self.priority_combo.set("Средний")
        self.priority_combo.pack(side=tk.RIGHT)

        tk.Label(add_card, text="Срок (ГГГГ-ММ-ДД)", font=("Segoe UI", 9), bg=self.card_color, fg=self.text_secondary, anchor=tk.W).pack(fill=tk.X, pady=(8,2))
        self.due_entry = tk.Entry(add_card, font=("Segoe UI", 10), relief=tk.FLAT, bd=0,
                                  highlightthickness=1, highlightcolor=self.accent_color, highlightbackground=self.border_color)
        self.due_entry.pack(fill=tk.X, pady=(0,8))

        # Кнопка добавить (акцентная)
        self.add_btn = tk.Button(add_card, text="➕ Добавить", font=("Segoe UI", 10, "bold"),
                                 bg=self.accent_color, fg="white", relief=tk.FLAT, padx=10, pady=6,
                                 command=self.add_task, activebackground=self.accent_hover, activeforeground="white")
        self.add_btn.pack(fill=tk.X, pady=(0,0))

        # Карточка списка задач
        list_card = tk.Frame(self.root, bg=self.card_color, relief=tk.FLAT, bd=0)
        list_card.pack(fill=tk.BOTH, expand=True, padx=20, pady=8)

        # Treeview
        columns = ("#", "Название", "Кат", "Пр", "Срок", "Статус")
        self.tree = ttk.Treeview(list_card, columns=columns, show="headings", height=10)
        self.tree.tag_configure("priority_high", background="#ffebee")
        self.tree.tag_configure("priority_medium", background="#fff8e1")
        self.tree.tag_configure("priority_low", background="#e8f5e9")

        self.tree.heading("#", text="№")
        self.tree.heading("Название", text="Название")
        self.tree.heading("Кат", text="Кат")
        self.tree.heading("Пр", text="Пр")
        self.tree.heading("Срок", text="Срок")
        self.tree.heading("Статус", text="Статус")
        self.tree.column("#", width=30, anchor=tk.CENTER)
        self.tree.column("Название", width=120)
        self.tree.column("Кат", width=40, anchor=tk.CENTER)
        self.tree.column("Пр", width=35, anchor=tk.CENTER)
        self.tree.column("Срок", width=60, anchor=tk.CENTER)
        self.tree.column("Статус", width=50, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(list_card, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<Double-1>", self.edit_task)
        self.tree.bind("<Button-3>", self.show_context_menu)

        # Нижняя панель (иконки)
        bottom_card = tk.Frame(self.root, bg=self.card_color, relief=tk.FLAT, bd=0)
        bottom_card.pack(fill=tk.X, padx=20, pady=(5, 15))

        # Кнопки с иконками
        btn_edit = tk.Button(bottom_card, text="✏️", font=("Segoe UI", 12),
                             command=self.edit_selected, relief=tk.FLAT,
                             bg=self.card_color, fg=self.text_secondary,
                             activebackground="#e0e0e0", activeforeground=self.text_primary)
        btn_edit.pack(side=tk.LEFT, padx=2)
        btn_edit.bind("<Enter>", lambda e: self.status_label.config(text="Редактировать"))
        btn_edit.bind("<Leave>", lambda e: self.status_label.config(text="Готово"))

        btn_delete = tk.Button(bottom_card, text="🗑️", font=("Segoe UI", 12),
                               command=self.delete_selected, relief=tk.FLAT,
                               bg=self.card_color, fg=self.text_secondary,
                               activebackground="#e0e0e0", activeforeground=self.text_primary)
        btn_delete.pack(side=tk.LEFT, padx=2)
        btn_delete.bind("<Enter>", lambda e: self.status_label.config(text="Удалить"))
        btn_delete.bind("<Leave>", lambda e: self.status_label.config(text="Готово"))

        btn_stats = tk.Button(bottom_card, text="📊", font=("Segoe UI", 12),
                              command=self.show_stats, relief=tk.FLAT,
                              bg=self.card_color, fg=self.text_secondary,
                              activebackground="#e0e0e0", activeforeground=self.text_primary)
        btn_stats.pack(side=tk.LEFT, padx=2)
        btn_stats.bind("<Enter>", lambda e: self.status_label.config(text="Статистика"))
        btn_stats.bind("<Leave>", lambda e: self.status_label.config(text="Готово"))

        btn_save = tk.Button(bottom_card, text="💾", font=("Segoe UI", 12),
                             command=self.manager.save, relief=tk.FLAT,
                             bg=self.card_color, fg=self.text_secondary,
                             activebackground="#e0e0e0", activeforeground=self.text_primary)
        btn_save.pack(side=tk.LEFT, padx=2)
        btn_save.bind("<Enter>", lambda e: self.status_label.config(text="Сохранить"))
        btn_save.bind("<Leave>", lambda e: self.status_label.config(text="Готово"))

        self.status_label = tk.Label(bottom_card, text="Готово", font=("Segoe UI", 9, "italic"),
                                     bg=self.card_color, fg=self.text_secondary)
        self.status_label.pack(side=tk.RIGHT)

    def update_filter_buttons(self):
        for mode, btn in self.filter_buttons.items():
            if mode == self.current_filter:
                btn.config(bg=self.accent_color, fg="white", activebackground=self.accent_hover, activeforeground="white")
            else:
                btn.config(bg="#f0f0f0", fg=self.text_primary, activebackground="#e0e0e0", activeforeground=self.text_primary)

    def set_filter(self, mode):
        self.current_filter = mode
        self.update_filter_buttons()
        self.refresh_task_list()

    def refresh_task_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        if self.current_filter == "active":
            tasks = self.manager.get_tasks(filter_completed=False)
        elif self.current_filter == "completed":
            tasks = self.manager.get_tasks(filter_completed=True)
        else:
            tasks = self.manager.get_all_tasks()

        priority_map = {0: "Низ", 1: "Сред", 2: "Выс"}
        for idx, task in enumerate(tasks, start=1):
            status = "✅" if task.completed else "⏳"
            if task.priority == 2:
                tag = "priority_high"
            elif task.priority == 1:
                tag = "priority_medium"
            else:
                tag = "priority_low"

            self.tree.insert("", tk.END, values=(
                idx,
                task.title[:14] + "…" if len(task.title) > 14 else task.title,
                task.category[:3],
                priority_map.get(task.priority, "Сред"),
                task.due_date[:5] if task.due_date else "—",
                status
            ), tags=(tag,))

        self.status_label.config(text=f"Всего: {len(tasks)}")

    def add_task(self):
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showwarning("Ошибка", "Введите название задачи")
            self.title_entry.focus()
            return
        category = self.category_combo.get()
        priority_str = self.priority_combo.get()
        priority_map = {"Низкий": 0, "Средний": 1, "Высокий": 2}
        priority = priority_map.get(priority_str, 1)
        due_date = self.due_entry.get().strip()

        task = Task(title, category, priority, due_date)
        self.manager.add_task(task)
        self.title_entry.delete(0, tk.END)
        self.due_entry.delete(0, tk.END)
        self.title_entry.focus()
        self.refresh_task_list()
        self.status_label.config(text=f"➕ Добавлено: {title[:20]}")

    def get_selected_task(self):
        selected = self.tree.selection()
        if not selected:
            return None
        item = selected[0]
        values = self.tree.item(item, "values")
        title_part = values[1].replace("…", "")
        # Поиск по началу названия (упрощённо)
        for t in self.manager.tasks:
            if t.title.startswith(title_part):
                return t
        return None

    def delete_selected(self):
        task = self.get_selected_task()
        if not task:
            messagebox.showinfo("Информация", "Выберите задачу")
            return
        if messagebox.askyesno("Подтверждение", f"Удалить '{task.title}'?"):
            idx = self.manager.tasks.index(task)
            self.manager.delete_task(idx)
            self.refresh_task_list()
            self.status_label.config(text=f"🗑 Удалено: {task.title[:20]}")

    def edit_selected(self):
        task = self.get_selected_task()
        if not task:
            messagebox.showinfo("Информация", "Выберите задачу")
            return
        self.edit_task_window(task)

    def edit_task(self, event=None):
        self.edit_selected()

    def edit_task_window(self, task):
        edit_win = tk.Toplevel(self.root)
        edit_win.title("Редактирование")
        edit_win.geometry("340x380")
        edit_win.configure(bg=self.bg_color)
        edit_win.transient(self.root)
        edit_win.grab_set()

        # Карточка
        card = tk.Frame(edit_win, bg=self.card_color, relief=tk.FLAT, bd=0)
        card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        tk.Label(card, text="Название", font=("Segoe UI", 9), bg=self.card_color, fg=self.text_secondary, anchor=tk.W).pack(fill=tk.X, pady=(0,2))
        title_var = tk.StringVar(value=task.title)
        entry_title = tk.Entry(card, textvariable=title_var, font=("Segoe UI", 10), relief=tk.FLAT, bd=0,
                               highlightthickness=1, highlightcolor=self.accent_color, highlightbackground=self.border_color)
        entry_title.pack(fill=tk.X, pady=(0,8))

        tk.Label(card, text="Категория", font=("Segoe UI", 9), bg=self.card_color, fg=self.text_secondary, anchor=tk.W).pack(fill=tk.X, pady=(0,2))
        cat_var = tk.StringVar(value=task.category)
        combo_cat = ttk.Combobox(card, textvariable=cat_var, values=["Работа", "Личное", "Учёба", "Другое"], font=("Segoe UI", 10), state="readonly")
        combo_cat.pack(fill=tk.X, pady=(0,8))

        tk.Label(card, text="Приоритет", font=("Segoe UI", 9), bg=self.card_color, fg=self.text_secondary, anchor=tk.W).pack(fill=tk.X, pady=(0,2))
        priority_map = {0: "Низкий", 1: "Средний", 2: "Высокий"}
        pri_var = tk.StringVar(value=priority_map.get(task.priority, "Средний"))
        combo_pri = ttk.Combobox(card, textvariable=pri_var, values=["Низкий", "Средний", "Высокий"], font=("Segoe UI", 10), state="readonly")
        combo_pri.pack(fill=tk.X, pady=(0,8))

        tk.Label(card, text="Срок (ГГГГ-ММ-ДД)", font=("Segoe UI", 9), bg=self.card_color, fg=self.text_secondary, anchor=tk.W).pack(fill=tk.X, pady=(0,2))
        due_var = tk.StringVar(value=task.due_date)
        entry_due = tk.Entry(card, textvariable=due_var, font=("Segoe UI", 10), relief=tk.FLAT, bd=0,
                             highlightthickness=1, highlightcolor=self.accent_color, highlightbackground=self.border_color)
        entry_due.pack(fill=tk.X, pady=(0,8))

        done_var = tk.BooleanVar(value=task.completed)
        chk_done = tk.Checkbutton(card, text="✅ Выполнена", variable=done_var,
                                  bg=self.card_color, fg=self.text_primary, font=("Segoe UI", 9),
                                  selectcolor=self.card_color, relief=tk.FLAT)
        chk_done.pack(anchor=tk.W, pady=5)

        def save_changes():
            new_title = title_var.get().strip()
            if not new_title:
                messagebox.showwarning("Ошибка", "Введите название")
                return
            task.title = new_title
            task.category = cat_var.get()
            pri_str = pri_var.get()
            pri_map_rev = {"Низкий": 0, "Средний": 1, "Высокий": 2}
            task.priority = pri_map_rev.get(pri_str, 1)
            task.due_date = due_var.get()
            task.completed = done_var.get()
            self.manager.save()
            self.refresh_task_list()
            edit_win.destroy()
            self.status_label.config(text="✅ Обновлено")

        btn_save = tk.Button(card, text="Сохранить", command=save_changes,
                             bg=self.accent_color, fg="white", relief=tk.FLAT, padx=15, pady=5,
                             activebackground=self.accent_hover, activeforeground="white")
        btn_save.pack(side=tk.LEFT, padx=(0,10), pady=15)

        btn_cancel = tk.Button(card, text="Отмена", command=edit_win.destroy,
                               bg="#f0f0f0", fg=self.text_primary, relief=tk.FLAT, padx=10, pady=5,
                               activebackground="#e0e0e0", activeforeground=self.text_primary)
        btn_cancel.pack(side=tk.LEFT, pady=15)

        entry_title.focus()

    def show_context_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0, bg=self.card_color, fg=self.text_primary)
        menu.add_command(label="✏️ Редактировать", command=self.edit_selected)
        menu.add_command(label="🗑 Удалить", command=self.delete_selected)
        menu.post(event.x_root, event.y_root)

    def show_stats(self):
        all_tasks = self.manager.get_all_tasks()
        total = len(all_tasks)
        completed = sum(1 for t in all_tasks if t.completed)
        active = total - completed
        categories = {}
        for t in all_tasks:
            categories[t.category] = categories.get(t.category, 0) + 1

        stats_win = tk.Toplevel(self.root)
        stats_win.title("Статистика")
        stats_win.geometry("340x400")
        stats_win.configure(bg=self.bg_color)
        stats_win.transient(self.root)
        stats_win.grab_set()

        card = tk.Frame(stats_win, bg=self.card_color, relief=tk.FLAT, bd=0)
        card.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        tk.Label(card, text="📊 Статистика", font=("Segoe UI", 16, "bold"), bg=self.card_color, fg=self.text_primary).pack(pady=10)

        tk.Label(card, text=f"Всего: {total}", font=("Segoe UI", 10), bg=self.card_color, fg=self.text_primary, anchor=tk.W).pack(fill=tk.X, padx=10)
        tk.Label(card, text=f"Выполнено: {completed} ({(completed/total*100 if total else 0):.0f}%)", font=("Segoe UI", 10), bg=self.card_color, fg=self.text_primary, anchor=tk.W).pack(fill=tk.X, padx=10)
        tk.Label(card, text=f"Активных: {active}", font=("Segoe UI", 10), bg=self.card_color, fg=self.text_primary, anchor=tk.W).pack(fill=tk.X, padx=10)

        progress = ttk.Progressbar(card, length=280, mode='determinate',
                                   maximum=total if total else 1, value=completed)
        progress.pack(pady=10, padx=10)

        tk.Label(card, text="По категориям:", font=("Segoe UI", 10, "bold"), bg=self.card_color, fg=self.text_primary, anchor=tk.W).pack(fill=tk.X, padx=10, pady=(10,0))
        for cat, count in categories.items():
            tk.Label(card, text=f"  {cat}: {count}", font=("Segoe UI", 9), bg=self.card_color, fg=self.text_secondary, anchor=tk.W).pack(fill=tk.X, padx=20)

        btn_close = tk.Button(card, text="Закрыть", command=stats_win.destroy,
                              bg="#f0f0f0", fg=self.text_primary, relief=tk.FLAT, padx=10, pady=4,
                              activebackground="#e0e0e0", activeforeground=self.text_primary)
        btn_close.pack(pady=15)