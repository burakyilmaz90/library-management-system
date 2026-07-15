import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from database import get_connection
from tkinter import ttk
import re


class SignUpWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        self.title("Sign Up")
        self.geometry("900x500")
        self.resizable(False, False)

        # ==== BACKGROUND ====
        bg = Image.open("signup.png")
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ==== COORDINATES ====
        X = 585
        Y = 65
        STEP = 55

        # USERNAME
        self.username_entry = tk.Entry(self, width=22, font=("Arial", 12))
        self.username_entry.place(x=X, y=Y)

        # GENDER
        self.gender_var = tk.StringVar()
        self.gender_var.set("Male")
        gender_list = ["Male", "Female"]
        self.gender_menu = tk.OptionMenu(self, self.gender_var, *gender_list)
        self.gender_menu.place(x=X, y=Y + STEP - 5)


        vcmd_phone = (self.register(self.validate_phone), "%P")
        self.phone_entry = tk.Entry(
            self,
            width=22,
            font=("Arial", 12),
            validate="key",
            validatecommand=vcmd_phone
        )
        self.phone_entry.place(x=X, y=Y + STEP * 2)

        # DEPARTMENT
        department_names = self.get_departments()  # Departman adlarını çek

        self.department_var = tk.StringVar()
        self.department_combo = ttk.Combobox(  # <-- 'tk' yerine 'ttk' kullanın
            self,
            textvariable=self.department_var,
            values=department_names,
            state="readonly",
            width=20,
            font=("Arial", 12)
        )
        self.department_combo.place(x=X, y=Y + STEP * 3)
        self.department_combo.set("Select Department")

        # EMAIL
        self.email_entry = tk.Entry(self, width=22, font=("Arial", 12))
        self.email_entry.place(x=X, y=Y + STEP * 4)

        # PASSWORD
        self.password_entry = tk.Entry(self, width=22, font=("Arial", 12), show="*")
        self.password_entry.place(x=X, y=Y + STEP * 5)

        # FAVORITE BOOK
        self.favorite_entry = tk.Entry(self, width=22, font=("Arial", 12))
        self.favorite_entry.place(x=X, y=Y + STEP * 6)

        # BUTTON
        tk.Button(
            self,
            text="CREATE ACCOUNT",
            width=18,
            bg="#D9C7BD", fg="#7A5C51",
            font=("Georgia", 13, "bold"),
            command=self.register_user
        ).place(x=635, y=Y + STEP * 7 + 10)

    def get_departments(self):
        conn = get_connection()
        cursor = conn.cursor()

        # Sadece departman adlarını çekiyoruz, ID'ler hafızada tutulacak
        cursor.execute("SELECT DepartmentID, DepartmentName FROM Departments ORDER BY DepartmentName")

        self.department_map = {name: id for id, name in cursor.fetchall()}

        conn.close()
        return list(self.department_map.keys())
    # -------------------------------------------------
    # PHONE NUMBER VALIDATION (YENİ EKLENDİ)
    # -------------------------------------------------
    def validate_phone(self, text):
        if text == "":
            return True   # silerken engel olmasın
        if len(text) > 11:
            return False  # maksimum 11 rakam
        return text.isdigit()  # sadece rakam

    # -------------------------------------------------
    # REGISTER USER — FULL VALIDATION
    # -------------------------------------------------
    def register_user(self):
        username = self.username_entry.get().strip()
        gender = self.gender_var.get().strip()
        phone = self.phone_entry.get().strip()
        dept = self.department_var.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        favorite = self.favorite_entry.get().strip()

        #  ALL FIELDS REQUIRED
        if (not username or not gender or not phone or
            not dept or not email or not password or not favorite):
            messagebox.showerror("Error", "All fields must be filled!")
            return

        #  PHONE MUST BE EXACTLY 11 DIGITS
        if len(phone) != 11:
            messagebox.showerror("Error", "Phone number must be exactly 11 digits!")
            return

        # Email validation
        if not (email.endswith("@gmail.com") or email.endswith("@hotmail.com")):
            messagebox.showerror("Error", "Email must end with @gmail.com or @hotmail.com")
            return


        if dept not in self.department_map:
           messagebox.showerror("Error", "Please select a valid department.")
           return

        department_id = self.department_map[dept]

        # Favorite book validation
        if len(favorite) < 2:
            messagebox.showerror("Error", "Favorite book must contain at least 2 letters.")
            return

        if not favorite.replace(" ", "").isalpha():
            messagebox.showerror("Error", "Favorite book must contain only letters.")
            return

        favorite = favorite.title()

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                        INSERT INTO Users
                       (FullName, Gender, Phone, DepartmentID, Email, PasswordHash, RoleID,
                        SecurityQuestion, SecurityAnswer)
                        VALUES (?, ?, ?, ?, ?, ?, 3,
                        'What is your favorite book?', ?)
                        """, (username, gender, phone, department_id, email, password, favorite))

            conn.commit()
            messagebox.showinfo("Success", "Account created successfully!")
            self.destroy()
            self.master.show_login()

        except Exception as e:
            messagebox.showerror("Error", f"Registration failed:\n{e}")


# ============================================================
# TEST MODE — terminalden çalıştırmak için
# ============================================================
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x500")

    root.go_back = lambda: print("BACK (test mode)")

    app = SignUpWindow(root)
    app.pack(fill="both", expand=True)

    root.mainloop()
