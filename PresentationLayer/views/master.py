from tkinter import Tk

class Master(Tk):
    def __init__(self,size='400x440'):
        super().__init__()
        self.size = size
        self.title("Task Management")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.geometry(self.size)

    def show(self):
        self.mainloop()