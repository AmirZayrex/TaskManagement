from ttkbootstrap import Frame, Treeview, Button, Scrollbar, VERTICAL
from tkinter import messagebox
from CommonLayer.enums.task_status import TaskStatus


class PendingTasksView(Frame):
    def __init__(self, master, main_view, current_user, user_service, task_service):
        super().__init__(master)

        self.main_view = main_view
        self.user_service = user_service
        self.task_service = task_service
        self.current_user = current_user

        self.current_tasks = []

        self._setup_layout()
        self._setup_treeview()
        self._create_buttons()
        self._load_tasks()

    # ---------- Layout ----------
    def _setup_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # ---------- Treeview ----------
    def _setup_treeview(self):
        self.tree_frame = Frame(self)
        self.tree_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        columns = ("Title", "Username", "Priority")

        self.tasks_table = Treeview(
            self.tree_frame,
            columns=columns,
            show="headings",
            style="info",
            height=15
        )

        for col in columns:
            self.tasks_table.heading(col, text=col)
            self.tasks_table.column(col, width=150, anchor="center")

        self.tasks_table.grid(row=0, column=0, sticky="nsew")

        # Scrollbar
        scrollbar = Scrollbar(self.tree_frame, orient=VERTICAL, command=self.tasks_table.yview)
        self.tasks_table.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")

        # Save selection
        self.tasks_table.bind("<<TreeviewSelect>>", self._on_task_select)

    # ---------- Buttons ----------
    def _create_buttons(self):
        btn_frame = Frame(self)
        btn_frame.grid(row=1, column=0, pady=(5, 10))

        self.approve_btn = Button(btn_frame, text="Approve Task", style="success", command=self._approve_task)
        self.approve_btn.grid(row=0, column=0, padx=10)

        self.reject_btn = Button(btn_frame, text="Reject / Delete Task", style="danger", command=self._reject_task)
        self.reject_btn.grid(row=0, column=1, padx=10)

    # ---------- Load Data ----------
    def _load_tasks(self):
        """Load only tasks with REQUEST_DONE status"""
        self.tasks_table.delete(*self.tasks_table.get_children())

        resp = self.task_service.get_tasks(current_user=self.current_user)
        if not resp.success:
            messagebox.showerror("Error", resp.message)
            return

        tasks = [t for t in resp.data if t.status == TaskStatus.REQUEST_DONE]
        self.current_tasks = tasks

        if not tasks:
            self.tasks_table.insert("", "end", values=("No Pending Tasks", "", ""))
            return

        for task in tasks:
            username = getattr(task, "user_username", "Unknown")
            priority = task.priority.value.replace("_", " ").title()
            self.tasks_table.insert("", "end", values=(task.title, username, priority))

    # ---------- Helpers ----------
    def _get_selected_task(self):
        selected = self.tasks_table.selection()
        if not selected:
            return None
        index = self.tasks_table.index(selected[0])
        if index < 0 or index >= len(self.current_tasks):
            return None
        return self.current_tasks[index]

    def _on_task_select(self, event):
        pass  # Optional: Highlight actions, etc.

    # ---------- Actions ----------
    def _approve_task(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return

        resp = self.task_service.update_task(task.id, self.current_user, TaskStatus.DONE)
        if resp.success:
            messagebox.showinfo("Success", "Task approved successfully.")
            self._load_tasks()
        else:
            messagebox.showerror("Error", resp.message)

    def _reject_task(self):
        task = self._get_selected_task()
        if not task:
            messagebox.showwarning("No selection", "Please select a task first.")
            return

        confirm = messagebox.askyesno("Reject Task", "Are you sure you want to reject/delete this task?")
        if not confirm:
            return

        resp = self.task_service.delete_task(task.id, self.current_user)
        if resp.success:
            messagebox.showinfo("Deleted", "Task has been removed.")
            self._load_tasks()
        else:
            messagebox.showerror("Error", resp.message)