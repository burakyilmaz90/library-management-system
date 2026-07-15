import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from database import get_connection
import re
from tkinter import ttk


class EditProfileWindow(tk.Toplevel):
    def __init__(self, master, user_id):
        super().__init__(master)
        self.master = master
        self.user_id = user_id

        self.title("Edit Profile")
        self.geometry("900x650")
        self.resizable(False, False)

        # ==== BACKGROUND ====
        bg = Image.open("editprofile.png")
        bg = bg.resize((900, 650))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ==== COORDS ====
        ENTRY_X = 400
        Y = 130
        STEP = 60

        # USERNAME
        self.username_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.username_entry.place(x=ENTRY_X, y=Y)

        # BIRTHDATE
        self.birth_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.birth_entry.place(x=ENTRY_X, y=Y + STEP)
        self.birth_entry.bind("<KeyRelease>", self.format_birthdate)

        # GENDER
        self.gender_var = tk.StringVar(value="Male")
        self.gender_menu = tk.OptionMenu(self, self.gender_var, "Male", "Female")
        self.gender_menu.place(x=ENTRY_X, y=Y + STEP * 2 - 5)

        # PHONE
        self.phone_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.phone_entry.place(x=ENTRY_X, y=Y + STEP * 3)

        # DEPARTMENT
        self.department_entry = ttk.Combobox(self, width=23, font=("Arial", 12))
        self.department_entry.place(x=ENTRY_X, y=Y + STEP * 4)
        self.load_departments()

        # EMAIL
        self.email_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.email_entry.place(x=ENTRY_X, y=Y + STEP * 5)

        # PASSWORD
        self.password_entry = tk.Entry(self, width=25, font=("Arial", 12), show="*")
        self.password_entry.place(x=ENTRY_X, y=Y + STEP * 6)

        # FAVORITE BOOK
        self.favorite_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.favorite_entry.place(x=ENTRY_X, y=Y + STEP * 7)

        # UPDATE BUTTON
        tk.Button(
            self,
            text="UPDATE PROFILE",
            width=20,
            bg="#D9C7BD", fg="#333",
            font=("Georgia", 13, "bold"),
            command=self.update_profile
        ).place(x=390, y=Y + STEP * 8 - 10)

        # Load user info
        self.load_user_info()

    # --------------------------------------------------
    def load_user_info(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT FullName, BirthDate, Gender, Phone, 
                   DepartmentID, Email, PasswordHash, SecurityAnswer
            FROM Users
            WHERE UserID = ?
        """, (self.user_id,))

        data = cursor.fetchone()

        if data:
            fullname, birth, gender, phone, dept, email, password, favbook = data

            self.username_entry.insert(0, fullname or "")
            self.birth_entry.insert(0, birth or "")
            self.gender_var.set(gender or "Male")
            self.phone_entry.insert(0, phone or "")
            for name, did in self.department_map.items():
                if did == dept:
                    self.department_entry.set(name)
                    break

            self.email_entry.insert(0, email or "")
            self.password_entry.insert(0, password or "")
            self.favorite_entry.insert(0, favbook or "")

    # --------------------------------------------------
    def format_birthdate(self, event):
        date = self.birth_entry.get()
        date = "".join([c for c in date if c.isdigit()])

        if len(date) > 2 and len(date) <= 4:
            date = date[:2] + "/" + date[2:]
        elif len(date) > 4:
            date = date[:2] + "/" + date[2:4] + "/" + date[4:8]

        date = date[:10]
        self.birth_entry.delete(0, tk.END)
        self.birth_entry.insert(0, date)

    def load_departments(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DepartmentID, DepartmentName
            FROM Departments
        """)

        departments = cursor.fetchall()

        self.department_map = {name: did for did, name in departments}
        self.department_entry["values"] = list(self.department_map.keys())

    # --------------------------------------------------
    def update_profile(self):
        fullname = self.username_entry.get().strip()
        birth = self.birth_entry.get().strip()
        gender = self.gender_var.get()
        phone = self.phone_entry.get().strip()
        dept_name = self.department_entry.get().strip()
        dept = self.department_map.get(dept_name)

        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        favbook = self.favorite_entry.get().strip()

        # Validations
        if not email.endswith("@gmail.com") and not email.endswith("@hotmail.com"):
            messagebox.showerror("Error", "Email must end with @gmail.com or @hotmail.com")
            return

        if birth and not re.match(r"^\d{2}/\d{2}/\d{4}$", birth):
            messagebox.showerror("Error", "Birth date must be DD/MM/YYYY")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE Users
            SET FullName=?, BirthDate=?, Gender=?, Phone=?, DepartmentID=?,
                Email=?, PasswordHash=?, SecurityAnswer=?
            WHERE UserID = ?
        """, (fullname, birth, gender, phone, dept, email, password, favbook, self.user_id))

        conn.commit()

        messagebox.showinfo("Success", "Profile updated successfully!")
        self.destroy()

