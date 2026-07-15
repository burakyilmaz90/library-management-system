import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from database import get_connection


class DamageReportFrame(tk.Frame):
    def __init__(self, master, staff_id, loan_id, copy_id):
        super().__init__(master)
        self.master = master
        self.staff_id = staff_id
        self.loan_id = loan_id
        self.copy_id = copy_id

        # ================= BACKGROUND =================
        bg = Image.open("reportpage.png")  # görsel adını buna göre ayarla
        bg = bg.resize((900, 500))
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

        # ================= TABLE =================
        columns = ("ID", "Book", "Member", "Date")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=6)

        for col, w in zip(columns, [60, 220, 180, 120]):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w)

        self.tree.place(x=60, y=120, width=580, height=200)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # ================= REPORT TYPE =================
        self.report_type = tk.StringVar(value="Damaged")

        tk.Radiobutton(
            self, text="Damaged",
            variable=self.report_type,
            value="Damaged",
            bg="#F7F1DF",
            font=("Georgia", 12)
        ).place(x=60, y=350)

        tk.Radiobutton(
            self, text="Lost",
            variable=self.report_type,
            value="Lost",
            bg="#F7F1DF",
            font=("Georgia", 12)
        ).place(x=180, y=350)

        # ================= DESCRIPTION =================
        tk.Label(
            self, text="Description",
            bg="#F7F1DF",
            font=("Georgia", 12, "bold")
        ).place(x=60, y=390)

        self.desc_entry = tk.Entry(self, width=45, font=("Arial", 11))
        self.desc_entry.place(x=60, y=420)

        # ================= REPAIRED =================
        self.repaired_var = tk.IntVar()
        tk.Checkbutton(
            self,
            text="Repaired",
            variable=self.repaired_var,
            bg="#F7F1DF",
            font=("Georgia", 11)
        ).place(x=420, y=350)

        # ================= SAVE =================
        tk.Button(
            self,
            text="SAVE REPORT",
            font=("Georgia", 12, "bold"),
            bg="#81C784",
            width=14,
            command=self.save_report
        ).place(x=700, y=420)

        self.load_reports()

    # ==================================================
    def load_reports(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                L.LoanID,
                B.Title,
                U.FullName,
                L.ReturnDate
            FROM Loans L
            JOIN BookCopies BC ON L.CopyID = BC.CopyID
            JOIN Books B ON BC.BookID = B.BookID
            JOIN Users U ON L.UserID = U.UserID
            LEFT JOIN DamageReports DR ON L.CopyID = DR.CopyID
            WHERE L.Status = 'Returned'
              AND DR.DamageReportID IS NULL
            ORDER BY L.ReturnDate DESC
        """)

        self.tree.delete(*self.tree.get_children())

        for row in cursor.fetchall():
            self.tree.insert(
                "",
                "end",
                values=(
                    row[0],
                    row[1],
                    row[2],
                    row[3]
                )
            )

        conn.close()

    # ==================================================


    # ==================================================
    def save_report(self):
        damage_type = self.report_type.get()
        description = self.desc_entry.get().strip()

        if not description:
            messagebox.showerror("Error", "Description required.")
            return

        # Damage fine policy
        if damage_type == "Damaged":
            fine_amount = 20
        elif damage_type == "Lost":
            fine_amount = 50
        else:
            fine_amount = 0

        conn = get_connection()
        cursor = conn.cursor()

        #  Damage report insert
        cursor.execute("""
            INSERT INTO DamageReports
                (CopyID, ReportDate, ReportedByUserID, Description, IsRepaired)
            VALUES
                (?, GETDATE(), ?, ?, 0)
        """, (
            self.copy_id,
            self.staff_id,
            f"{damage_type} - {description}"
        ))

        # Fine insert
        if fine_amount > 0:
            cursor.execute("""
                INSERT INTO Fines
                    (LoanID, FineType, Amount, CreatedDate, IsPaid)
                VALUES
                    (?, ?, ?, GETDATE(), 0)
            """, (
                self.loan_id,
                damage_type.upper(),
                fine_amount
            ))

        #  LOST → Copy unavailable
        if damage_type == "Lost":
            cursor.execute("""
                UPDATE BookCopies
                SET Status = 'Unavailable'
                WHERE CopyID = ?
            """, (self.copy_id,))

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success",
            f"Damage report saved.\nFine applied: {fine_amount} ₺"
        )

        self.master.go_back()

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0])["values"]
        self.loan_id = values[0]

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT CopyID FROM Loans WHERE LoanID = ?", (self.loan_id,))
        self.copy_id = cursor.fetchone()[0]
        conn.close()


