import tkinter as tk
import os
from tkinter import messagebox
from Library.database import get_connection
from PIL import Image, ImageTk


class AdminLoginPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill="both", expand=True)

        # ===== BACKGROUND =====
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "login.png")
        bg = Image.open(bg_path).resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ===== TITLE =====


        # ===== USERNAME =====
        self.username = tk.Entry(self, width=50)
        self.username.place(x=560, y=210)

        # ===== PASSWORD =====
        self.password = tk.Entry(self, show="*", width=50)
        self.password.place(x=560, y=260)

        # ===== LOGIN BUTTON =====
        tk.Button(
            self,
            text="LOGIN",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            width=15,
            command=self.login
        ).place(x=560, y=290)

    def login(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT UserID, FullName
            FROM Users
            WHERE FullName = ?
              AND PasswordHash = ?
              AND RoleID = 1
        """, (
            self.username.get(),
            self.password.get()
        ))

        row = cursor.fetchone()
        conn.close()

        print("LOGIN RESULT:", row)

        if row:
            self.master.show_admin_dashboard(row[0], row[1])
        else:
            messagebox.showerror(
                "Access Denied",
                "Only admin users can log in."
            )
