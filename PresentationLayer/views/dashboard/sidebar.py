from ttkbootstrap import Frame, Button, PhotoImage, Separator
from ttkbootstrap.constants import X
import os

class SideBar(Frame):
    def __init__(self, master, callback_dict, show_users=True, show_tasks=True, show_pending=True):
        super().__init__(master, style="secondary")
        self.callback_dict = callback_dict or {}
        self.show_users = show_users
        self.show_tasks = show_tasks
        self.show_pending = show_pending

        self._load_icons()
        self._create_widgets()
        self.pack_propagate(False)

    def _icon_path(self, name):
        base = os.path.join(os.path.dirname(__file__), "..", "assets", "icons")
        return os.path.join(base, f"{name}.png")

    def _load_icons(self):
        self.icons = {}
        for key in ("users", "tasks", "pending", "logout"):
            try:
                path = self._icon_path(key)
                if os.path.exists(path):
                    self.icons[key] = PhotoImage(file=path)
                else:
                    self.icons[key] = None  # آیکون نامعتبر → None
            except:
                self.icons[key] = None

    def _create_button(self, text, icon_key, command, style="light"):
        icon = self.icons.get(icon_key)

        if icon is not None:   # فقط اگر تصویر معتبره
            return Button(self, text=f"  {text}", image=icon, compound="left",
                          style=style, command=command)
        else:
            return Button(self, text=text, style=style, command=command)

    def _create_widgets(self):
        top = Frame(self, style="secondary")
        top.pack(fill=X, padx=8, pady=(12, 6))

        if self.show_users:
            btn = self._create_button("Users", "users", self.callback_dict.get("users"))
            btn.pack(fill=X, padx=8, pady=6)

        if self.show_tasks:
            btn = self._create_button("Tasks", "tasks", self.callback_dict.get("tasks"))
            btn.pack(fill=X, padx=8, pady=6)

        if self.show_pending:
            btn = self._create_button("Pending Approvals", "pending", self.callback_dict.get("pending"))
            btn.pack(fill=X, padx=8, pady=6)

        Separator(self).pack(fill=X, padx=8, pady=(12, 8))

        btn_logout = self._create_button("Logout", "logout", self.callback_dict.get("logout"), style="danger-outline")
        btn_logout.pack(fill=X, padx=8, pady=6)