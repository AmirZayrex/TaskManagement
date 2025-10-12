from ttkbootstrap import Frame, Button, PhotoImage, Separator
from ttkbootstrap.constants import X
import os


class SideBar(Frame):
    """
    Vertical sidebar with icon buttons.
    - callback_dict keys: "users", "tasks", "pending", "logout"
    """
    def __init__(self, master, callback_dict, show_users=True, show_tasks=True, show_pending=True):
        super().__init__(master, style="secondary")  # خاکستری کلی
        self.callback_dict = callback_dict or {}
        self.show_users = show_users
        self.show_tasks = show_tasks
        self.show_pending = show_pending

        self._load_icons()
        self._create_widgets()
        # give some padding inside sidebar
        self.pack_propagate(False)

    def _icon_path(self, name):
        # مسیرها را طبق پروژه‌ات تنظیم کن
        base = os.path.join(os.path.dirname(__file__), "..", "assets", "icons")
        return os.path.join(base, f"{name}.png")

    def _load_icons(self):
        # بارگذاری امن آیکون‌ها؛ اگر پیدا نشد از None استفاده می‌کنیم
        self.icons = {}
        for key in ("users", "tasks", "pending", "logout"):
            try:
                path = self._icon_path(key)
                if os.path.exists(path):
                    self.icons[key] = PhotoImage(file=path)
                else:
                    self.icons[key] = None
            except Exception:
                self.icons[key] = None

    def _create_widgets(self):
        # یک فریم بالایی کوچک برای لوگو/عنوان
        top = Frame(self, style="secondary")
        top.pack(fill=X, padx=8, pady=(12, 6))
        # (اختیاری) می‌توان اینجا یک Label با لوگو یا متن گذاشت
        # ttkbootstrap.Label(top, text="Admin", font=("Helvetica", 14, "bold")).pack()

        # دکمه‌ها عمودی و پهن
        if self.show_users:
            Button(self,
                   image=self.icons.get("users"),
                   text="  Users",
                   compound="left",
                   style="light",
                   command=self.callback_dict.get("users")).pack(fill=X, padx=8, pady=6)

        if self.show_tasks:
            Button(self,
                   image=self.icons.get("tasks"),
                   text="  Tasks",
                   compound="left",
                   style="light",
                   command=self.callback_dict.get("tasks")).pack(fill=X, padx=8, pady=6)

        if self.show_pending:
            Button(self,
                   image=self.icons.get("pending"),
                   text="  Pending Approvals",
                   compound="left",
                   style="light",
                   command=self.callback_dict.get("pending")).pack(fill=X, padx=8, pady=6)

        Separator(self, orient="horizontal").pack(fill=X, padx=8, pady=(12, 8))

        # Logout همیشه نشان داده می‌شود
        Button(self,
               image=self.icons.get("logout"),
               text="  Logout",
               compound="left",
               style="danger-outline",
               command=self.callback_dict.get("logout")).pack(fill=X, padx=8, pady=6)