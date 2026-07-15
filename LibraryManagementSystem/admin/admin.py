import tkinter as tk
import os
from PIL import Image, ImageTk


class AdminDashboard(tk.Frame):
    def __init__(self, master, user_id, fullname):
        super().__init__(master)
        self.master = master
        self.user_id = user_id
        self.fullname = fullname

        # ================= BACKGROUND =================
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "admin.png")
        bg = Image.open(bg_path).resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)

        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ================= TITLE =================
        tk.Label(
            self,
            text="ADMIN PANEL",
            font=("Georgia", 20, "bold"),
            bg="#F7F1E3"
        ).place(x=350, y=40)

        # ================= BUTTON 1 =================
        tk.Button(
            self,
            text="ADD NEW STAFF",
            font=("Georgia", 13, "bold"),
            bg="#D9C7BD",
            width=20,
            command=self.master.show_add_new_staff
        ).place(x=330, y=140)

        # ================= BUTTON 2  =================
        tk.Button(
            self,
            text="STAFF ACTIVATION",
            font=("Georgia", 13, "bold"),
            bg="#D9C7BD",
            width=20,
            command=self.master.show_staff_activation
        ).place(x=330, y=200)
        tk.Button(
            self,
            text="MEMBER CLASSIFICATION",
            font=("Georgia", 13, "bold"),
            bg="#D9C7BD",
            width=22,
            command=self.master.show_member_classification
        ).place(x=330, y=380)

        tk.Button(
            self,
            text="MEMBERSHIP POLICY",
            font=("Georgia", 13, "bold"),
            bg="#D9C7BD",
            width=20,
            command=self.master.show_membership_policy
        ).place(x=330, y=260)

        tk.Button(
            self,
            text="OVERVIEW",
            font=("Georgia", 13, "bold"),
            bg="#D9C7BD",
            width=20,
            command=self.master.show_admin_overview
        ).place(x=330, y=90)

        tk.Button(
            self,
            text="FINES & PAYMENTS",
            font=("Georgia", 13, "bold"),
            bg="#D9C7BD",
            width=20,
            command=lambda: self.master.show_fines_payments(self.user_id, self.fullname)
        ).place(x=330, y=320)

        # ================= BACK =================
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            command=self.master.go_back
        ).place(x=20, y=20)
