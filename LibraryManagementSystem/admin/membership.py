import tkinter as tk
import os
from tkinter import ttk, messagebox
from Library.database import get_connection
from PIL import Image, ImageTk


class MembershipPolicyPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill="both", expand=True)

        # ===== BACKGROUND =====
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "membershippolicy.png")
        bg = Image.open(bg_path)
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)


        # ===== FORM =====
        LABEL_X = 200
        ENTRY_X = 420
        Y = 120
        GAP = 45

        # MEMBERSHIP TYPE

        self.type_cb = ttk.Combobox(self, state="readonly", width=25)
        self.type_cb.place(x=ENTRY_X, y=Y)
        self.type_cb.bind("<<ComboboxSelected>>", self.load_policy)

        # MAX LOANS

        self.max_loans = tk.Entry(self, width=28)
        self.max_loans.place(x=ENTRY_X, y=Y+GAP)

        # LOAN DAYS

        self.loan_days = tk.Entry(self, width=28)
        self.loan_days.place(x=ENTRY_X, y=Y+2*GAP)

        # DESCRIPTION

        self.desc = tk.Entry(self, width=28)
        self.desc.place(x=ENTRY_X, y=Y+3*GAP)

        # SAVE BUTTON
        tk.Button(
            self,
            text="SAVE / UPDATE",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            command=self.save_policy
        ).place(x=ENTRY_X+20, y=Y+4*GAP)

        self.load_types()

        # ===== BACK BUTTON =====
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            command=self.master.go_back
        ).place(x=20, y=20)

    # ===== LOAD TYPES =====
    def load_types(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT TypeName FROM MembershipTypes")
        self.type_cb["values"] = [r[0] for r in cursor.fetchall()]
        conn.close()

    # ===== LOAD POLICY =====
    def load_policy(self, event):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT MaxLoanCount, MaxLoanDays, Description
            FROM MembershipTypes
            WHERE TypeName = ?
        """, (self.type_cb.get(),))
        row = cursor.fetchone()
        conn.close()

        if row:
            self.max_loans.delete(0, tk.END)
            self.loan_days.delete(0, tk.END)
            self.desc.delete(0, tk.END)

            self.max_loans.insert(0, row[0])
            self.loan_days.insert(0, row[1])
            self.desc.insert(0, row[2])

    # ===== SAVE =====
    def save_policy(self):
        if not self.max_loans.get().isdigit() or not self.loan_days.get().isdigit():
            messagebox.showerror("Error", "Numeric values required")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE MembershipTypes
            SET MaxLoanCount = ?, MaxLoanDays = ?, Description = ?
            WHERE TypeName = ?
        """, (
            self.max_loans.get(),
            self.loan_days.get(),
            self.desc.get(),
            self.type_cb.get()
        ))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Policy updated successfully")
