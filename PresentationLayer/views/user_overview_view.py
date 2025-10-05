from ttkbootstrap import Label, Button, Treeview, Frame

from BusinessLogicLayer.services.user_service import UserService


class UserOverviewView(Frame):
    def __init__(self, master, user_service: UserService, main_view):
        super().__init__(master)

        self.user_service = user_service
        self.main_view = main_view

    def _setup_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    def _setup_widgets(self):
        Label(self)