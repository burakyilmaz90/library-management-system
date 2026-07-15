import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from database import get_connection


class LoansWindow(tk.Frame):
    def __init__(self, master, user_id):
        super().__init__(master)
        self.master = master
        self.user_id = user_id

        # ================= BACKGROUND =================
        bg = Image.open("loans.png")
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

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

        # Tüm Loan'ları Göster Butonu
        tk.Button(
            self,
            text="TÜM LOANLAR",
            font=("Georgia", 10, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=15,

            command=lambda: self.load_loans(filter_status="ALL")
        ).place(x=40, y=110)

        # Aktif Loan'ları Göster Butonu
        tk.Button(
            self,
            text="AKTİF LOANLAR",
            font=("Georgia", 10, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=15,

            command=lambda: self.load_loans(filter_status="Active")
        ).place(x=170, y=110)


        # ================= TABLE =================
        columns = ("Book", "User", "LoanDate", "DueDate", "Status")
        self.table = ttk.Treeview(self, columns=columns, show="headings")
        self.table.place(x=40, y=150, width=820, height=280)

        self.table.heading("Book", text="Book Title")
        self.table.heading("User", text="User Name")
        self.table.heading("LoanDate", text="Loan Date")
        self.table.heading("DueDate", text="Due Date")
        self.table.heading("Status", text="Status")

        self.table.column("Book", width=220)
        self.table.column("User", width=180)
        self.table.column("LoanDate", width=140)
        self.table.column("DueDate", width=140)
        self.table.column("Status", width=120)

        self.load_loans()

        # ================= EXTEND BUTTON =================


        tk.Button(
            self,
            text="REQUEST EXTENSION",
            command=self.request_extension
        ).place(x=270,y=445)

    # ====================================================
    # LOAD LOANS (NO IDS SHOWN)
    # ====================================================
    def load_loans(self, filter_status="ALL"):
        conn = get_connection()
        cursor = conn.cursor()

        self.table.delete(*self.table.get_children())


        sql_query = """
                    SELECT L.LoanID, \
                           B.Title, \
                           U.FullName, \
                           L.LoanDate, \
                           L.DueDate, \
                           L.Status
                    FROM Loans L
                             JOIN Users U ON L.UserID = U.UserID
                             JOIN BookCopies BC ON L.CopyID = BC.CopyID
                             JOIN Books B ON BC.BookID = B.BookID
                    WHERE L.UserID = ? \
                    """

        # SQL parametre listesi
        params = [self.user_id]

        if filter_status != "ALL":
            # Eğer 'Active' gibi belirli bir filtre varsa, WHERE koşulunu ekle
            sql_query += " AND L.Status = ?"
            params.append(filter_status)


        sql_query += " ORDER BY L.LoanDate DESC"


        cursor.execute(sql_query, tuple(params))

        for loan_id, title, fullname, loan_date, due_date, status in cursor.fetchall():
            self.table.insert(
                "",
                "end",
                iid=str(loan_id),
                values=(
                    title,
                    fullname,
                    str(loan_date),
                    str(due_date),
                    status
                )
            )

        conn.close()
    # ====================================================
    # EXTEND LOAN (1 TIME ONLY)
    # ====================================================
    def extend_loan(self):
        selected = self.table.selection()

        if not selected:
            messagebox.showerror("Error", "Select a loan!")
            return

        loan_id = int(selected[0])

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT Status
            FROM Loans
            WHERE LoanID = ?
        """, (loan_id,))

        row = cursor.fetchone()
        if not row:
            return

        status = row[0]

        if status == "Extended":
            messagebox.showerror(
                "Error",
                "This loan has already been extended."
            )
            return

        cursor.execute("""
            UPDATE Loans
            SET DueDate = DATEADD(day, 5, DueDate),
                Status = 'Extended'
            WHERE LoanID = ?
        """, (loan_id,))

        conn.commit()

        messagebox.showinfo(
            "Success",
            "Loan extended by 5 days (one-time only)."
        )

        self.load_loans()

    def request_extension(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showerror("Error", "Select a loan first!")
            return

        loan_id = int(selected[0])

        conn = get_connection()
        cursor = conn.cursor()

        # Sadece ACTIVE loan uzatılabilir
        cursor.execute("""
            UPDATE Loans
            SET Status = 'ExtensionRequested'
            WHERE LoanID = ?
              AND Status = 'Active'
        """, (loan_id,))

        if cursor.rowcount == 0:
            messagebox.showerror(
                "Error",
                "This loan cannot be extended."
            )
            return

        conn.commit()
        messagebox.showinfo(
            "Success",
            "Extension request sent to staff."
        )

        self.load_loans()



