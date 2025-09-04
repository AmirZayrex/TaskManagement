from ttkbootstrap import Label, Button, Frame
from BusinessLogicLayer.services.user_service import UserService
from PresentationLayer.components.placeholder_entry import PlaceholderEntry
import logging

logger = logging.getLogger(__name__)


# TODO Add Unit test and integration test
class LoginView(Frame):
    def __init__(self, master, main_view, user_service: UserService):
        super().__init__(master)

        self.main_view = main_view
        self.service = user_service

        self._configure_layout()
        self._initialize_widgets()
        self._initialize_buttons()
        self.setup_keyboard_bindings()

    def _configure_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    def _initialize_widgets(self):
        self.form_frame = Frame(self)
        self.form_frame.grid(row=0, column=0, padx=50, pady=50)

        title_label = Label(
            self.form_frame,
            text="Welcome to login 👋",
            font=("Helvetica", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 20))

        self.username_entry = PlaceholderEntry(self.form_frame, placeholder="Username")
        self.username_entry.grid(row=1, column=0, pady=10, ipadx=5, ipady=5)

        self.password_entry = PlaceholderEntry(self.form_frame, placeholder="Password", is_pasword=True)
        self.password_entry.grid(row=2, column=0, pady=10, ipadx=5, ipady=5)

        self.error_label = Label(self.form_frame, text="", foreground="red")
        self.error_label.grid(row=3, column=0, pady=10)

    def _initialize_buttons(self):
        self.login_btn = Button(
            self.form_frame,
            text="Login",
            command=self._handle_login,
            bootstyle="outline-success",
            width=20
        )
        self.login_btn.grid(row=4, column=0, pady=(10, 5))

    def _handle_login(self):
        try:
            username = self.username_entry.get_value().strip()
            password = self.password_entry.get_value()

            if not username:
                return self._show_error_and_focus("Username cannot be empty", self.username_entry)
            if not password:
                return self._show_error_and_focus("Password cannot be empty", self.password_entry)

            # جلوگیری از کلیک چندباره
            self.login_btn.config(state="disabled")
            response = self.service.login(username, password)
            self.login_btn.config(state="normal")

            if response.success:
                self._handle_successful_login(response.data)
            else:
                self.password_entry.delete(0, 'end')
                self.password_entry.focus_set()
                return self._show_error_and_focus(response.message, self.username_entry)

        except Exception as e:
            logger.error(f"[LoginView] Error: {e}")
            self.error_label.config(text="An unexpected error occurred.")
            self.login_btn.config(state="normal")

    def _handle_successful_login(self, user_dto):
        self.error_label.config(text="")
        self._clear_fields()
        # انتقال به صفحه‌ی Home و ارسال user_dto
        self.main_view.switch_frame("home", user=user_dto)

    def setup_keyboard_bindings(self):
        self.focus()
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus_set())
        self.password_entry.bind("<Return>", lambda e: self._handle_login())

    def _show_error_and_focus(self, message: str, widget):
        self.error_label.config(text=message)
        widget.focus_set()
        self._shake_widget(widget)

    def _shake_widget(self, widget):
        parent = widget.master
        info = parent.grid_info()
        base_padx = int(info.get("padx", 0))

        def move(offset):
            parent.grid_configure(padx=base_padx + offset)

        for i, offset in enumerate([0, 10, 0, 10, 0]):
            parent.after(i * 50, lambda o=offset: move(o))

    def _clear_fields(self):
        self.username_entry.delete(0, "end")
        self.password_entry.delete(0, "end")