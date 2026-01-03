from ttkbootstrap import Toplevel, Label, Entry, Button, Combobox, Frame
from tkinter import messagebox
from CommonLayer.enums.user_role import UserRole


class AddUserView(Toplevel):
    def __init__(self, master, user_service, callback=None):
        super().__init__(master)
        self.title("Add User")
        self.user_service = user_service
        self.callback = callback

        self.geometry("350x250")
        self.resizable(False, False)

        self._create_widgets()

    # ---------- Widgets ----------
    def _create_widgets(self):
        frame = Frame(self, padding=20)
        frame.pack(fill="both", expand=True)

        # Username
        Label(frame, text="Username:", font=("Helvetica", 11)).grid(row=0, column=0, sticky="w", pady=5)
        self.username_entry = Entry(frame)
        self.username_entry.grid(row=0, column=1, pady=5, padx=10)

        # Password
        Label(frame, text="Password:", font=("Helvetica", 11)).grid(row=1, column=0, sticky="w", pady=5)
        self.password_entry = Entry(frame, show="*")
        self.password_entry.grid(row=1, column=1, pady=5, padx=10)

        # Role
        Label(frame, text="Role:", font=("Helvetica", 11)).grid(row=2, column=0, sticky="w", pady=5)
        self.role_combo = Combobox(frame, values=["Default User", "Manager"], state="readonly")
        self.role_combo.current(0)
        self.role_combo.grid(row=2, column=1, pady=5, padx=10)

        # Buttons
        Button(frame, text="Add", style="success", command=self._add_user).grid(row=3, column=0, pady=15)
        Button(frame, text="Cancel", style="danger", command=self.destroy).grid(row=3, column=1, pady=15)

    # ---------- Logic ----------
    def _add_user(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role_text = self.role_combo.get()

        if not username or not password:
            messagebox.showwarning("Warning", "All fields are required.")
            return

        # Role mapping
        role = UserRole.DEFAULT_USER if role_text == "Default User" else UserRole.MANAGER

        # Send to service
        response = self.user_service.create_user(username=username, password=password, role=role)

        if response.success:
            messagebox.showinfo("Success", "User added successfully.")
            if self.callback:
                self.callback()
            self.destroy()
        else:
            messagebox.showerror("Error", response.message)