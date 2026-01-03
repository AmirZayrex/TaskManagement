from ttkbootstrap import Frame, Treeview, Button, Scrollbar, VERTICAL, Label
from tkinter import messagebox
from PresentationLayer.components.add_user_view import AddUserView


class UserOverviewView(Frame):
    def __init__(self, master, main_view, current_user, user_service):
        super().__init__(master)

        self.main_view = main_view
        self.current_user = current_user
        self.user_service = user_service
        self.users = []

        self._configure_layout()
        self._create_title()
        self._create_buttons()
        self._setup_treeview()
        self._load_users()

    # ---------- Layout ----------
    def _configure_layout(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # ---------- Title ----------
    def _create_title(self):
        Label(self, text="👥 Users Overview", font=("Helvetica", 16, "bold")).grid(
            row=0, column=0, sticky="w", padx=10, pady=(10, 5)
        )

    # ---------- Buttons ----------
    def _create_buttons(self):
        buttons_frame = Frame(self)
        buttons_frame.grid(row=2, column=0, sticky="w", padx=10, pady=5)

        self.add_btn = Button(buttons_frame, text="Add User", style="success", command=self._add_user)
        self.add_btn.pack(side="left", padx=5)

        self.delete_btn = Button(buttons_frame, text="Delete User", style="danger", command=self._delete_user)
        self.delete_btn.pack(side="left", padx=5)

        self.refresh_btn = Button(buttons_frame, text="Refresh", style="info", command=self._load_users)
        self.refresh_btn.pack(side="left", padx=5)

    # ---------- Treeview ----------
    def _setup_treeview(self):
        tree_frame = Frame(self)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)

        columns = ("ID", "Username", "Role")
        self.tree = Treeview(tree_frame, columns=columns, show="headings", style="info", height=15)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150 if col == "Username" else 100, anchor="center")

        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = Scrollbar(tree_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")

    # ---------- Load Users ----------
    def _load_users(self):
        self.tree.delete(*self.tree.get_children())
        response = self.user_service.get_all_users()

        if not response.success:
            messagebox.showerror("Error", response.message)
            return

        self.users = response.data or []

        for user in self.users:
            role = getattr(user.role, "value", str(user.role)).replace("_", " ").title()
            self.tree.insert("", "end", values=(user.id, user.username, role))

        # اگر لیست خالی بود
        if not self.users:
            self.tree.insert("", "end", values=("", "No users available", ""))

    # ---------- Add User ----------
    def _add_user(self):
        AddUserView(self, self.user_service, callback=self._load_users)

    # ---------- Delete User ----------
    def _delete_user(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a user.")
            return

        index = self.tree.index(selected[0])
        user = self.users[index]

        if messagebox.askyesno("Confirm", f"Delete user '{user.username}'?"):
            resp = self.user_service.delete_user(user.id)
            if resp.success:
                messagebox.showinfo("Deleted", "User deleted successfully.")
                self._load_users()
            else:
                messagebox.showerror("Error", resp.message)