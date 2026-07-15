import tkinter as tk
from tkinter import ttk, messagebox
import os
from PIL import Image, ImageTk
from Library.database import get_connection


class StaffActivationPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # ================= BACKGROUND =================
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "activation.png")  # görsel adı
        bg = Image.open(bg_path).resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)

        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ================= BACK =================
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            command=self.master.go_back
        ).place(x=20, y=20)

        # ================= FILTERS =================
        self.name_entry = tk.Entry(self, width=25)
        self.name_entry.place(x=260, y=120)

        self.status_combo = ttk.Combobox(
            self,
            values=["ALL", "ACTIVE", "INACTIVE"],
            state="readonly",
            width=15
        )
        self.status_combo.current(0)
        self.status_combo.place(x=520, y=120)

        tk.Button(
            self,
            text="SEARCH",
            bg="#D9C7BD",
            width=10,
            command=self.load_staff
        ).place(x=690, y=115)

        # ================= TABLE =================
        self.tree = ttk.Treeview(
            self,
            columns=("ID", "Name", "Status"),
            show="headings",
            height=8
        )

        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Staff Name")
        self.tree.heading("Status", text="Status")

        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Name", width=300)
        self.tree.column("Status", width=120, anchor="center")

        self.tree.place(x=100, y=170, width=700, height=200)

        # ================= ACTION BUTTONS =================
        tk.Button(
            self,
            text="ACTIVATE STAFF",
            bg="#D9C7BD",
            width=18,
            command=lambda: self.set_status(1)
        ).place(x=470, y=400)

        tk.Button(
            self,
            text="DEACTIVATE STAFF",
            bg="#D9C7BD",
            width=18,
            command=lambda: self.set_status(0)
        ).place(x=240, y=400)

        self.load_staff()

    # ==================================================
    def load_staff(self):
        name_filter = self.name_entry.get().strip()
        status_filter = self.status_combo.get()

        conn = get_connection()
        cursor = conn.cursor()

        query = """
        SELECT U.UserID, U.FullName, U.IsActive
        FROM Users U
        JOIN Roles R ON U.RoleID = R.RoleID
        WHERE R.RoleName = 'STAFF'
        """
        params = []

        if name_filter:
            query += " AND U.FullName LIKE ?"
            params.append(f"%{name_filter}%")

        if status_filter == "ACTIVE":
            query += " AND U.IsActive = 1"
        elif status_filter == "INACTIVE":
            query += " AND U.IsActive = 0"

        cursor.execute(query, params)

        self.tree.delete(*self.tree.get_children())

        for uid, name, active in cursor.fetchall():
            status_text = "ACTIVE" if active else "INACTIVE"
            self.tree.insert("", "end", values=(uid, name, status_text))

    # ==================================================
    def set_status(self, status):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a staff member!")
            return

        staff_id = self.tree.item(selected[0])["values"][0]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE Users SET IsActive = ? WHERE UserID = ?",
            (status, staff_id)
        )
        conn.commit()

        self.load_staff()
