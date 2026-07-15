import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from database import get_connection


class ForgotPasswordWindow(tk.Toplevel):
    def __init__(self, master, user_id):
        super().__init__(master)
        self.master = master
        self.user_id = user_id

        self.title("Forgot Password")
        self.geometry("900x500")
        self.resizable(False, False)

        # ==== BACKGROUND ====
        bg = Image.open("Forgot.png")
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # === First: Find user ===
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT SecurityAnswer
            FROM Users
            WHERE UserID = ?;
        """, (user_id,))

        row = cursor.fetchone()

        if not row:
            messagebox.showerror("Error", "User not found!")
            self.destroy()
            return

        self.correct_answer = (row[0] or "").lower()

        # === Security Question Input ===

        self.answer_entry = tk.Entry(self, width=30, font=("Arial", 14),
                                     bg="#E6E6E6", bd=0)
        self.answer_entry.place(x=500, y=290, height=30)

        tk.Button(self, text="Verify",
                  width=12,
                  bg="#D9C7BD", fg="#7A5C51",
                  font=("Georgia", 12, "bold"),
                  command=self.verify_answer).place(x=500, y=335)

    # -----------------------------------------------------
    def verify_answer(self):
        answer = (self.answer_entry.get().strip().lower())

        if answer != self.correct_answer:
            messagebox.showerror("Error", "Wrong answer!")
            return

        self.show_new_password_field()

    # -----------------------------------------------------
    def show_new_password_field(self):
        tk.Label(self, text="New Password",
                 bg="#F8EDEB",
                 fg="#7A5C51",
                 font=("Georgia", 18, "bold")).place(x=500, y=380)

        self.new_pass_entry = tk.Entry(self, width=30, font=("Arial", 14),
                                       bg="#E6E6E6", show="*", bd=0)
        self.new_pass_entry.place(x=500, y=420, height=30)

        tk.Button(self, text="Update",
                  width=12,
                  bg="#D9C7BD", fg="#7A5C51",
                  font=("Georgia", 12, "bold"),
                  command=self.update_password).place(x=500, y=460)

    # -----------------------------------------------------
    def update_password(self):
        new_pass = self.new_pass_entry.get().strip()

        if not new_pass:
            messagebox.showerror("Error", "Password cannot be empty!")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE Users
            SET PasswordHash = ?
            WHERE UserID = ?;
        """, (new_pass, self.user_id))

        conn.commit()

        messagebox.showinfo("Success", "Password updated!")
        self.destroy()
        self.master.show_login()
