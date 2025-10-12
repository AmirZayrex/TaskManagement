from ttkbootstrap import Frame, Label, Button
from ttkbootstrap.icons import Icon
from datetime import datetime
import tkinter as tk


class Header(Frame):
    def __init__(self, master, title="Dashboard"):
        super().__init__(master, bootstyle="secondary", padding=10)
        self.pack(fill="x", padx=10, pady=(10, 5))
        self.title = title
        self._create_widgets()
        self._update_clock()

    def _create_widgets(self):
        """ایجاد ساختار دو‌ستونه هدر"""

        # بخش چپ (عنوان داشبورد)
        left_frame = Frame(self, bootstyle="secondary")
        left_frame.pack(side="left", fill="x", expand=True)
        Label(
            left_frame,
            text=self.title,
            font=("Helvetica", 20, "bold"),
            bootstyle="inverse-secondary"
        ).pack(side="left", padx=10)

        # بخش راست (آیکون‌ها + ساعت)
        right_frame = Frame(self, bootstyle="secondary")
        right_frame.pack(side="right")

        # 🔔 آیکون نوتیف
        notif_icon = Icon("bell")
        Button(
            right_frame,
            image=notif_icon,
            text="",
            bootstyle="secondary",
            command=lambda: print("Notifications clicked")
        ).pack(side="left", padx=6)
        self.notif_icon = notif_icon  # جلوگیری از GC

        # 👤 آیکون پروفایل
        profile_icon = Icon("person-circle")
        Button(
            right_frame,
            image=profile_icon,
            text="",
            bootstyle="secondary",
            command=lambda: print("Profile clicked")
        ).pack(side="left", padx=6)
        self.profile_icon = profile_icon

        # 🕓 ساعت زنده
        self.clock_label = Label(
            right_frame,
            text=datetime.now().strftime("%H:%M:%S"),
            font=("Helvetica", 12),
            bootstyle="inverse-secondary"
        )
        self.clock_label.pack(side="left", padx=10)

    def _update_clock(self):
        """به‌روزرسانی ساعت هر ثانیه"""
        current_time = datetime.now().strftime("%H:%M:%S")
        self.clock_label.configure(text=current_time)
        self.after(1000, self._update_clock)