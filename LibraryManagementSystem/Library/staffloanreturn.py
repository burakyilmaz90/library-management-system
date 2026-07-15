import tkinter as tk
from tkinter import ttk, messagebox
import os
from PIL import Image, ImageTk
from database import get_connection
from datetime import datetime


class LoanManagementPage(tk.Frame):
    def __init__(self, master, member_id, staff_id):
        super().__init__(master)
        self.master = master
        self.member_id = member_id
        self.staff_id = staff_id
        self._nav_args = (member_id, staff_id)
        ...


        # ===== BACKGROUND =====
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "staffloanreturn.png")
        bg = Image.open(bg_path).resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ===== BACK =====
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            command=self.master.go_back
        ).place(x=20, y=20)

        # ===== FILTER BUTTONS =====
        tk.Button(
            self,
            text="SHOW ALL",
            bg="#D9C7BD",
            width=12,
            command=lambda: self.load_loans("ALL")
        ).place(x=520, y=110)

        tk.Button(
            self,
            text="SHOW ACTIVE",
            bg="#D9C7BD",
            width=12,
            command=lambda: self.load_loans("ACTIVE")
        ).place(x=650, y=110)

        # ===== TABLE =====
        columns = (
            "Barcode",
            "Book",
            "LoanDate",
            "DueDate",
            "ReturnDate",
            "Status",
            "Damage"
        )

        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=8)
        self.tree.place(x=60, y=150, width=780, height=230)

        headers = [
            "Barcode",
            "Book Name",
            "Loan Date",
            "Due Date",
            "Return Date",
            "Status",
            "Damage"
        ]

        widths = [120, 200, 100, 100, 100, 80, 80]

        for c, h, w in zip(columns, headers, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="center")

        # ===== RETURN BUTTON =====
        tk.Button(
            self,
            text="RETURN BOOK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            width=16,
            command=self.return_book
        ).place(x=640, y=410)

        self.load_loans("ALL")

        tk.Button(
            self,
            text="DAMAGE REPORT",
            font=("Georgia", 12, "bold"),
            bg="#F4B266",
            width=16,
            command=self.open_damage_report
        ).place(x=460, y=410)

    # =========================================
    def load_loans(self, mode="ALL"):
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT
                L.LoanID,
                BC.Barcode,
                B.Title,
                L.LoanDate,
                L.DueDate,
                L.ReturnDate,
                L.Status,
                CASE
                    WHEN DR.DamageReportID IS NULL THEN 'NO'
                    ELSE 'YES'
                END
            FROM Loans L
            JOIN BookCopies BC ON L.CopyID = BC.CopyID
            JOIN Books B ON BC.BookID = B.BookID
            LEFT JOIN DamageReports DR ON BC.CopyID = DR.CopyID
            WHERE L.UserID = ?
        """

        if mode == "ACTIVE":
            query += " AND L.Status = 'Active'"

        cursor.execute(query, (self.member_id,))
        self.tree.delete(*self.tree.get_children())

        for row in cursor.fetchall():
            loan_id = row[0]
            self.tree.insert(
                "",
                "end",
                iid=str(loan_id),
                values=row[1:]
            )

    # =========================================
    def return_book(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a loan first!")
            return

        loan_id = int(selected[0])
        values = self.tree.item(selected[0])["values"]

        barcode = values[0]
        status = values[5]
        due_date = values[3]

        if status != "Active":
            messagebox.showerror("Error", "Only ACTIVE loans can be returned!")
            return

        conn = get_connection()
        cursor = conn.cursor()

        #  Extension kontrolü
        cursor.execute("""
            SELECT TOP 1 NewDueDate
            FROM LoanExtensions
            WHERE LoanID = ?
            ORDER BY ExtendedDate DESC
        """, (loan_id,))
        ext = cursor.fetchone()

        cursor.execute("SELECT GETDATE()")
        today = cursor.fetchone()[0]

        # string → datetime fix
        if isinstance(due_date, str):
            due_date = due_date.split(".")[0]
            due_date = datetime.strptime(due_date, "%Y-%m-%d %H:%M:%S")

        effective_due = ext[0] if ext else due_date

        # ================= OVERDUE + FINE =================
        if effective_due < today:
            days_overdue = (today - effective_due).days
            DAILY_FINE = 5
            fine_amount = days_overdue * DAILY_FINE

            confirm = messagebox.askyesno(
                "Overdue Book",
                f"This book is overdue!\n\n"
                f"Days overdue: {days_overdue}\n"
                f"Fine amount: {fine_amount} ₺\n\n"
                f"Penalty will be applied.\n"
                f"Do you still want to accept the return?"
            )

            if not confirm:
                return

            #  FINE INSERT
            cursor.execute("""
                INSERT INTO Fines
                (LoanID, FineType, Amount, CreatedDate, IsPaid)
                VALUES (?, 'OVERDUE', ?, GETDATE(), 0)
            """, (loan_id, fine_amount))

        # ================= RETURN =================
        cursor.execute("""
            UPDATE Loans
            SET ReturnDate = GETDATE(),
                Status = 'Returned'
            WHERE LoanID = ?
        """, (loan_id,))

        cursor.execute("""
            UPDATE BookCopies
            SET Status = 'Available'
            WHERE Barcode = ?
        """, (barcode,))

        conn.commit()
        messagebox.showinfo("Success", "Book returned successfully.")

        self.load_loans("ACTIVE")

    def open_damage_report(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a loan first!")
            return

        loan_id = int(selected[0])

        # CopyID al
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT CopyID
            FROM Loans
            WHERE LoanID = ?
        """, (loan_id,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            messagebox.showerror("Error", "Copy not found.")
            return

        copy_id = row[0]

        # DamageReportFrame aç
        from damagereport import DamageReportFrame
        self.master.show_frame(
            DamageReportFrame,
            self.staff_id,  # staff_id
            # staff_id
            loan_id,
            copy_id
        )

