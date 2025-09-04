import ttkbootstrap as ttk
from tkinter import StringVar

class PlaceholderEntry(ttk.Entry):
    def __init__(self, master=None, placeholder: str = "", is_password: bool = False, **kwargs):
        self.var = StringVar()
        super().__init__(master, textvariable=self.var, **kwargs)

        self.placeholder = placeholder
        self.is_password = is_password
        self.default_fg = "grey"
        self.normal_fg = "black"

        self._show_char = "*" if is_password else ""

        self._add_placeholder()

        # Bind focus events
        self.bind("<FocusIn>", self._clear_placeholder)
        self.bind("<FocusOut>", self._restore_placeholder)

    def _add_placeholder(self):
        self.var.set(self.placeholder)
        self.config(foreground=self.default_fg, show="")

    def _clear_placeholder(self, event):
        if self.var.get() == self.placeholder:
            self.var.set("")
            self.config(foreground=self.normal_fg, show=self._show_char)

    def _restore_placeholder(self, event):
        if self.var.get() == "":
            self._add_placeholder()

    def get_value(self) -> str:
        if self.var.get() == self.placeholder:
            return ""
        return self.var.get()
