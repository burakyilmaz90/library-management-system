import tkinter as tk
from tkinter import ttk, messagebox
import os
from PIL import Image, ImageTk
from Library.database import get_connection
import re


class AddNewStaffWindow(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # MAPS (Name -> ID)
        self.department_map = {}
        self.role_map = {}

        # ================= BACKGROUND =================
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "addnew.png")

        bg = Image.open(bg_path)
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)

        self.bg_label = tk.Label(self, image=self.bg_img)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.bg_label.lower()

        # ================= BACK BUTTON =================
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=8,
            command=self.master.go_back
        ).place(x=20, y=20)

        # ================= COORDS =================
        ENTRY_X = 380
        Y = 90
        STEP = 42

        # ================= INPUTS =================
        self.name_entry = self.make_entry(ENTRY_X, Y)
        self.surname_entry = self.make_entry(ENTRY_X, Y + STEP)
        self.birth_entry = self.make_entry(ENTRY_X, Y + STEP * 2)

        # Gender
        self.gender_combo = ttk.Combobox(
            self,
            values=["Male", "Female"],
            state="readonly",
            width=23
        )
        self.gender_combo.current(0)
        self.gender_combo.place(x=ENTRY_X, y=Y + STEP * 3)

        self.phone_entry = self.make_entry(ENTRY_X, Y + STEP * 4)

        # Department
        self.department_combo = ttk.Combobox(
            self,
            state="readonly",
            width=23
        )
        self.department_combo.place(x=ENTRY_X, y=Y + STEP * 5)

        self.email_entry = self.make_entry(ENTRY_X, Y + STEP * 6)

        self.password_entry = tk.Entry(
            self,
            width=25,
            font=("Arial", 12),
            show="*"
        )
        self.password_entry.place(x=ENTRY_X, y=Y + STEP * 7)

        # Role
        self.role_combo = ttk.Combobox(
            self,
            state="readonly",
            width=23
        )
        self.role_combo.place(x=ENTRY_X, y=Y + STEP * 8)

        # ================= CREATE BUTTON =================
        tk.Button(
            self,
            text="CREATE STAFF",
            font=("Georgia", 13, "bold"),
            bg="#D9C7BD",
            width=18,
            command=self.create_staff
        ).place(x=360, y=Y + STEP * 9 + 10)

        # Load combo data
        self.load_departments()
        self.load_roles()

    # ==================================================
    def make_entry(self, x, y):
        e = tk.Entry(self, width=25, font=("Arial", 12))
        e.place(x=x, y=y)
        return e

    # ==================================================
    def load_departments(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DepartmentID, DepartmentName
            FROM Departments
        """)

        rows = cursor.fetchall()
        self.department_map = {name: did for did, name in rows}
        self.department_combo["values"] = list(self.department_map.keys())

    # ==================================================
    def load_roles(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT RoleID, RoleName
            FROM Roles
        """)

        rows = cursor.fetchall()
        self.role_map = {name: rid for rid, name in rows}
        self.role_combo["values"] = list(self.role_map.keys())

    # ==================================================
    def create_staff(self):
        name = self.name_entry.get().strip()
        surname = self.surname_entry.get().strip()
        birth = self.birth_entry.get().strip()
        gender = self.gender_combo.get()
        phone = self.phone_entry.get().strip()
        dept_name = self.department_combo.get()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        role_name = self.role_combo.get()

        if not all([name, surname, dept_name, email, password, role_name]):
            messagebox.showerror("Error", "All required fields must be filled!")
            return

        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            messagebox.showerror("Error", "Invalid email format!")
            return

        department_id = self.department_map.get(dept_name)
        role_id = self.role_map.get(role_name)

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM Users WHERE Email = ?", (email,))
        if cursor.fetchone():
            messagebox.showerror("Error", "This email already exists!")
            return

        fullname = f"{name} {surname}"

        cursor.execute("""
            INSERT INTO Users
            (FullName, BirthDate, Gender, Phone, DepartmentID,
             Email, PasswordHash, RoleID, IsActive)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
        """, (
            fullname,
            birth or None,
            gender,
            phone,
            department_id,
            email,
            password,
            role_id
        ))

        conn.commit()
        messagebox.showinfo("Success", "New staff created successfully!")
        self.master.go_back()
