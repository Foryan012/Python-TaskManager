# src/main.py
import tkinter as tk
from gui import TaskMasterApp

if __name__ == "__main__":
    root = tk.Tk()
    app = TaskMasterApp(root)
    root.mainloop()