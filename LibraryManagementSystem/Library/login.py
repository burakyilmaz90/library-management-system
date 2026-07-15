import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from database import get_connection
from forgot_password import ForgotPasswordWindow
from signup import SignUpWindow


class LoginFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master




        # --- Load Background ---
        bg_image = Image.open("WELCOME-2[1].png")
        bg_image = bg_image.resize((900, 500))
        self.bg_photo = ImageTk.PhotoImage(bg_image)
        tk.Label(self, image=self.bg_photo).place(x=0, y=0, relwidth=1, relheight=1)

        # BACK BUTTON
        tk.Button(
            self,
            text="← BACK",
            bg="#C9B09A",
            font=("Georgia", 12, "bold"),
            command=self.master.go_back
        ).place(x=20, y=20)

        # USERNAME
        self.fullname_entry = tk.Entry(
            self,
            width=28,
            bg="white",
            fg="#333",
            font=("Arial", 12),
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightbackground="#7A5C51",
            highlightcolor="#7A5C51"
        )
        self.fullname_entry.place(x=560, y=185, height=28)

        # PASSWORD
        self.password_entry = tk.Entry(
            self,
            width=28,
            bg="white",
            fg="#333",
            font=("Arial", 12),
            bd=1,
            relief="solid",
            show="*",
            highlightthickness=1,
            highlightbackground="#7A5C51",
            highlightcolor="#7A5C51"
        )

        self.password_entry.place(x=560, y=265, height=28)

        # FORGOT PASSWORD
        self.forgot_btn = tk.Button(
            self,
            text="Forget My Password",
            bg="#FFFFFF",
            fg="#C29D8B",
            font=("Arial", 10),
            bd=0,
            command=self.forgot_password
        )
        self.forgot_btn.place_forget()

        # ENTRY
        tk.Button(
            self,
            text="ENTRY",
            width=12,
            bg="#D9C7BD",
            font=("Georgia", 12, "bold"),
            command=self.login
        ).place(x=570, y=350)

        # SIGN UP
        tk.Button(
            self,
            text="SIGN UP",
            width=12,
            bg="#D9C7BD",
            font=("Georgia", 12, "bold"),
            command=self.open_signup
        ).place(x=690, y=350)

    # --------------------------------------------------------
    def login(self):
        fullname = self.fullname_entry.get().strip()
        password = self.password_entry.get().strip()

        if not fullname or not password:
            messagebox.showerror("Error", "Please fill all fields!")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT U.UserID
            FROM Users U
            JOIN Roles R ON U.RoleID = R.RoleID
            WHERE U.FullName = ?
              AND U.PasswordHash = ?
              AND R.RoleName = ?
        """, (fullname, password, self.master.selected_role))

        user = cursor.fetchone()

        if not user:
            self.forgot_btn.place(x=585, y=305)
            messagebox.showerror("Error", "Wrong username or password!")
            return

        user_id = user[0]
        role = self.master.selected_role

        if role == "MEMBER":
            self.master.show_member_dashboard(user_id)
        elif role == "STAFF":
            self.master.show_staff_dashboard(user_id)


    def show_login(self):
        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = LoginFrame(self)  # ❗ self = App
        self.current_frame.pack(fill="both", expand=True)

    # --------------------------------------------------------
    def forgot_password(self):
        fullname = self.fullname_entry.get().strip()
        if not fullname:
            messagebox.showerror("Error", "Please enter your fullname first!")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT UserID FROM Users WHERE FullName=?", (fullname,))
        row = cursor.fetchone()

        if not row:
            messagebox.showerror("Error", "User not found!")
            return

        ForgotPasswordWindow(self.master, row[0])

    # --------------------------------------------------------
    def open_signup(self):
        SignUpWindow(self.master)
