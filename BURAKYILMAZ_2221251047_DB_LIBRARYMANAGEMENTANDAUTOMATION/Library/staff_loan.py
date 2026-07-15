import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from database import get_connection


class LoanExtensionManagement(tk.Frame):
    def __init__(self, master, staff_id):
        super().__init__(master)
        self.master = master
        self.staff_id = staff_id

        # ================= BACKGROUND =================
        bg = Image.open("staffloan.png")  # görsel adını sen ayarla
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ================= BACK =================
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            command=self.master.go_back
        ).place(x=20, y=20)

        # ================= BUTTONS =================
        tk.Button(
            self,
            text="APPROVE",
            font=("Georgia", 12, "bold"),
            bg="#81C784",
            fg="white",
            width=14,
            command=self.approve_extension
        ).place(x=560, y=110)

        tk.Button(
            self,
            text="REJECT",
            font=("Georgia", 12, "bold"),
            bg="#E57373",
            fg="white",
            width=14,
            command=self.reject_extension
        ).place(x=720, y=110)

        # ================= TABLE =================
        columns = (
            "Book",
            "Member",
            "LoanDate",
            "DueDate",
            "Overdue",
            "HasReservation",
            "MemberOK"
        )

        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=8)
        self.tree.place(x=60, y=160, width=780, height=260)

        headings = [
            "Book Title",
            "Member",
            "Loan Date",
            "Current Due",
            "Overdue?",
            "Has Reservation?",
            "Member OK?"
        ]

        widths = [160, 140, 100, 110, 90, 120, 90]

        for col, head, w in zip(columns, headings, widths):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w, anchor="center")

        self.load_pending_extensions()

    # =====================================================
    # LOAD PENDING EXTENSION REQUESTS
    # =====================================================
    def load_pending_extensions(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                L.LoanID,
                B.Title,
                U.FullName,
                L.LoanDate,
                L.DueDate,
                L.UserID,
                B.BookID
            FROM Loans L
            JOIN BookCopies BC ON L.CopyID = BC.CopyID
            JOIN Books B ON BC.BookID = B.BookID
            JOIN Users U ON L.UserID = U.UserID
            WHERE L.Status = 'ExtensionRequested'
        """)

        rows = cursor.fetchall()
        self.tree.delete(*self.tree.get_children())

        cursor.execute("SELECT GETDATE()")
        today = cursor.fetchone()[0]

        for loan_id, title, member, loan_date, due_date, user_id, book_id in rows:

            overdue = "YES" if due_date < today else "NO"

            # başka reservation var mı?
            cursor.execute("""
                SELECT 1
                FROM Reservations
                WHERE BookID = ?
                  AND Status = 'Pending'
            """, (book_id,))
            has_res = "YES" if cursor.fetchone() else "NO"


            cursor.execute("""
                SELECT COUNT(*)
                FROM Loans
                WHERE UserID = ?
                  AND Status = 'Active'
            """, (user_id,))
            active_loans = cursor.fetchone()[0]
            member_ok = "YES" if active_loans <= 3 else "NO"

            self.tree.insert(
                "",
                "end",
                iid=str(loan_id),
                values=(
                    title,
                    member,
                    str(loan_date),
                    str(due_date),
                    overdue,
                    has_res,
                    member_ok
                )
            )

    # =====================================================
    # APPROVE
    # =====================================================
    def approve_extension(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a loan request first!")
            return

        loan_id = int(selected[0])
        conn = get_connection()

        try:
            cursor = conn.cursor()

            #  Mevcut DueDate al
            cursor.execute("""
                SELECT DueDate
                FROM Loans
                WHERE LoanID = ?
            """, (loan_id,))
            row = cursor.fetchone()

            if not row:
                messagebox.showerror("Error", "Loan not found.")
                return

            old_due_date = row[0]

            #  SABİT UZATMA (5 GÜN)
            EXTENSION_DAYS = 5

            cursor.execute(
                "SELECT DATEADD(day, ?, ?)",
                (EXTENSION_DAYS, old_due_date)
            )
            new_due_date = cursor.fetchone()[0]

            #  Loans update
            cursor.execute("""
                UPDATE Loans
                SET DueDate = ?, Status = 'Active'
                WHERE LoanID = ?
            """, (new_due_date, loan_id))

            #  Extension log
            cursor.execute("""
                INSERT INTO LoanExtensions
                    (LoanID, OldDueDate, NewDueDate, ExtendedDate, ExtendedByUserID)
                VALUES
                    (?, ?, ?, GETDATE(), ?)
            """, (
                loan_id,
                old_due_date,
                new_due_date,
                self.staff_id
            ))

            conn.commit()
            messagebox.showinfo("Success", "Loan extension approved.")
            self.load_pending_extensions()

        finally:
            conn.close()

    # =====================================================
    # REJECT
    # =====================================================
    def reject_extension(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a loan request first!")
            return

        loan_id = int(selected[0])

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE Loans
            SET Status = 'Active'
            WHERE LoanID = ?
        """, (loan_id,))

        conn.commit()
        messagebox.showinfo("Success", "Loan extension rejected.")
        self.load_pending_extensions()


# ================= TEST =================
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x500")
    root.title("Loan Extension Management")

    root.go_back = lambda: print("BACK")

    LoanExtensionManagement(root, staff_id=1).pack(fill="both", expand=True)
    root.mainloop()
