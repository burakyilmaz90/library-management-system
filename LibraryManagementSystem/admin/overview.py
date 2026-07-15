import tkinter as tk
import os
from PIL import Image, ImageTk
from Library.database import get_connection


class AdminOverviewPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # ================= BACKGROUND =================
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "overview.png")  # görsel adı
        bg = Image.open(bg_path).resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)

        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ================= BACK BUTTON =================
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            width=8,
            command=self.master.go_back
        ).place(x=20, y=20)

        # ================= NUMBERS =================
        stats = self.fetch_stats()


        self.make_number(stats["users"], 165, 185)
        self.make_number(stats["books"], 420, 185)
        self.make_number(stats["copies"], 715, 185)

        self.make_number(stats["active_loans"], 165, 340)
        self.make_number(stats["overdue_loans"], 420, 340)
        self.make_number(stats["unpaid_fines"], 715, 340)

    # ==================================================
    def make_number(self, value, x, y):
        tk.Label(
            self,
            text=str(value),
            font=("Georgia", 28, "bold"),
            bg="#FDE1D3",
            fg="#3A2F2A"
        ).place(x=x, y=y)

    # ==================================================
    def fetch_stats(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM Users")
        users = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM Books")
        books = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM BookCopies")
        copies = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM Loans
            WHERE ReturnDate IS NULL
        """)
        active_loans = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM Loans
            WHERE ReturnDate IS NULL AND DueDate < GETDATE()
        """)
        overdue_loans = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM Fines
            WHERE IsPaid = 0
        """)
        unpaid_fines = cursor.fetchone()[0]

        return {
            "users": users,
            "books": books,
            "copies": copies,
            "active_loans": active_loans,
            "overdue_loans": overdue_loans,
            "unpaid_fines": unpaid_fines
        }
