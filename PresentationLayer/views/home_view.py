from ttkbootstrap import Frame, Label, Button
from BusinessLogicLayer.services.user_service import UserService


class HomeView(Frame):
    def __init__(self, master, main_view, user_service:UserService):
        super().__init__(master)

        self.main_view = main_view
        self.user_service = user_service

    def _configure_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    def _initialize_widgets(self):
        self.form_frame = Frame(self)
        self.form_frame.grid(row=0, column=0, padx=50, pady=50)

        title_label = Label(self.form_frame, text="Task Management 🧑‍💻", font=("Helvetica", 16, "bold"))
        title_label.grid(row=0, column=0, pady=(0,20))

        