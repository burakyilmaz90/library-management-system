import tkinter as tk
from PIL import Image, ImageTk


class RoleSelectionFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # === BACKGROUND ===
        bg = Image.open("roleselection.png")   # PNG adını doğru koy!
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)

        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ==== BUTTON COORDINATES ====
        BTN_X = 350
        BTN_WIDTH = 18
        BASE_Y = 260
        GAP = 55

        # MEMBER BUTTON
        tk.Button(
            self,
            text="MEMBER",
            font=("Georgia", 14, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: self.choose_role("MEMBER")
        ).place(x=BTN_X, y=BASE_Y)

        # LIBRARIAN BUTTON
        tk.Button(
            self,
            text="LIBRARIAN",
            font=("Georgia", 14, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: self.choose_role("STAFF")
        ).place(x=BTN_X, y=BASE_Y + GAP)



    def choose_role(self, role):
        self.master.selected_role = role
        self.master.show_login()


# Standalone test:
