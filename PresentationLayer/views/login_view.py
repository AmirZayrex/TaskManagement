from ttkbootstrap import Label, Button, Frame
from BusinessLogicLayer.services.user_service import UserService
from PresentationLayer.components.placeholder_entry import PlaceholderEntry
import logging

logger = logging.getLogger(__name__)


class LoginView(Frame):
    def __init__(self, master, main_view, user_service: UserService):
        super().__init__(master)

        self.main_view = main_view
        self.service = user_service
        self._log_prefix = "[LoginView]"  # برای همه لاگ‌ها

        self._configure_layout()
        self._initialize_widgets()
        self._initialize_buttons()
        self._setup_keyboard_bindings()

    # ---------- Layout ----------
    def _configure_layout(self):
        try:
            self.grid_rowconfigure(0, weight=1)
            self.grid_columnconfigure(0, weight=1)
            logger.debug(f"{self._log_prefix} _configure_layout executed successfully")
        except Exception as e:
            logger.error(f"{self._log_prefix} _configure_layout error: {e}")

    # ---------- Widgets ----------
    def _initialize_widgets(self):
        try:
            self.form_frame = Frame(self, padding=30, bootstyle="light")
            self.form_frame.grid(row=0, column=0, padx=50, pady=50)

            title_label = Label(
                self.form_frame,
                text="🔐 Task Management Login",
                font=("Helvetica", 18, "bold"),
                bootstyle="primary"
            )
            title_label.grid(row=0, column=0, pady=(0, 10))

            subtitle_label = Label(
                self.form_frame,
                text="Please enter your credentials to continue",
                font=("Helvetica", 10),
                bootstyle="secondary"
            )
            subtitle_label.grid(row=1, column=0, pady=(0, 20))

            self.username_entry = PlaceholderEntry(self.form_frame, placeholder="Username")
            self.username_entry.grid(row=2, column=0, pady=10, ipadx=8, ipady=8)

            self.password_entry = PlaceholderEntry(
                self.form_frame, placeholder="Password", is_password=True
            )
            self.password_entry.grid(row=3, column=0, pady=10, ipadx=8, ipady=8)

            self.error_label = Label(self.form_frame, text="", foreground="red")
            self.error_label.grid(row=4, column=0, pady=(5, 10))

            logger.debug(f"{self._log_prefix} _initialize_widgets executed successfully")
        except Exception as e:
            logger.error(f"{self._log_prefix} _initialize_widgets error: {e}")

    # ---------- Buttons ----------
    def _initialize_buttons(self):
        try:
            self.login_btn = Button(
                self.form_frame,
                text="Login",
                command=self._handle_login,
                bootstyle="success, outline",
                width=20
            )
            self.login_btn.grid(row=5, column=0, pady=(10, 5))
            logger.debug(f"{self._log_prefix} _initialize_buttons executed successfully")
        except Exception as e:
            logger.error(f"{self._log_prefix} _initialize_buttons error: {e}")

    # ---------- Handlers ----------
    def _handle_login(self):
        method_prefix = f"{self._log_prefix} _handle_login"
        try:
            username = self.username_entry.get_value().strip()
            password = self.password_entry.get_value()
            logger.debug(f"{method_prefix} called with username='{username}'")

            if not username:
                return self._show_error_and_focus("Username cannot be empty", self.username_entry)
            if not password:
                return self._show_error_and_focus("Password cannot be empty", self.password_entry)

            self.login_btn.config(state="disabled")
            response = self.service.login(username, password)
            self.login_btn.config(state="normal")

            if response.success:
                logger.info(f"{method_prefix} login successful for user '{username}'")
                self._handle_successful_login(response.data)
            else:
                logger.warning(f"{method_prefix} login failed: {response.message}")
                self.password_entry.delete(0, 'end')
                self.password_entry.focus_set()
                return self._show_error_and_focus(response.message, self.password_entry)

        except Exception as e:
            logger.error(f"{method_prefix} unexpected error: {e}")
            self.error_label.config(text="An unexpected error occurred.")
            self.login_btn.config(state="normal")

    def _handle_successful_login(self, user_dto):
        method_prefix = f"{self._log_prefix} _handle_successful_login"
        try:
            self.error_label.config(text="")
            self._clear_fields()
            self.main_view.switch_frame(name="home", user=user_dto)
            logger.info(f"{method_prefix} switched to home view for user '{user_dto.username}'")
        except Exception as e:
            logger.error(f"{method_prefix} error: {e}")
        try:
            # (کد اصلی سوئیچ به صفحه بعد)
            self.main_view.switch_frame("home")
        except Exception as e:
            import traceback
            print("---- DEBUG LOGIN ERROR ----")
            traceback.print_exc()
            print("---- END DEBUG ----")

    # ---------- Keyboard ----------
    def _setup_keyboard_bindings(self):
        try:
            self.focus()
            self.username_entry.bind("<Return>", lambda e: self.password_entry.focus_set())
            self.password_entry.bind("<Return>", lambda e: self._handle_login())
            logger.debug(f"{self._log_prefix} _setup_keyboard_bindings executed successfully")
        except Exception as e:
            logger.error(f"{self._log_prefix} _setup_keyboard_bindings error: {e}")

    # ---------- Helpers ----------
    def _show_error_and_focus(self, message: str, widget):
        method_prefix = f"{self._log_prefix} _show_error_and_focus"
        logger.warning(f"{method_prefix}: {message}")
        self.error_label.config(text=message)
        widget.focus_set()
        self._shake_widget(widget)

    def _shake_widget(self, widget):
        method_prefix = f"{self._log_prefix} _shake_widget"
        try:
            parent = widget.master
            info = parent.grid_info()
            base_padx = int(info.get("padx", 0))

            def move(offset):
                parent.grid_configure(padx=base_padx + offset)

            for i, offset in enumerate([0, 10, 0, 10, 0]):
                parent.after(i * 50, lambda o=offset: move(o))

            logger.debug(f"{method_prefix} executed successfully")
        except Exception as e:
            logger.error(f"{method_prefix} error: {e}")

    def _clear_fields(self):
        method_prefix = f"{self._log_prefix} _clear_fields"
        try:
            self.username_entry.delete(0, "end")
            self.password_entry.delete(0, "end")
            logger.debug(f"{method_prefix} executed successfully")
        except Exception as e:
            logger.error(f"{method_prefix} error: {e}")