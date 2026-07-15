import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from database import get_connection


class ReservationWindow(tk.Frame):
    def __init__(self, master, user_id):
        super().__init__(master)
        self.master = master
        self.user_id = user_id
        self.selected_book_id = None

        # ================= BACKGROUND =================
        bg = Image.open("reservation.png")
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

        # ================= INPUT COORDS =================
        X = 180
        Y = 100
        STEP = 35

        # ===== ENTRY → COMBOBOX =====
        self.book_entry = ttk.Combobox(self, width=23)
        self.book_entry.place(x=X, y=Y)

        self.author_entry = ttk.Combobox(self, width=23)
        self.author_entry.place(x=X, y=Y + STEP)

        self.year_entry = ttk.Combobox(self, width=23)
        self.year_entry.place(x=X, y=Y + STEP * 2)

        self.category_entry = ttk.Combobox(self, width=23)
        self.category_entry.place(x=X + 470, y=Y)

        self.publisher_entry = ttk.Combobox(self, width=23)
        self.publisher_entry.place(x=X + 470, y=Y + STEP)

        # ================= ENTER =================
        tk.Button(
            self,
            text="ENTER",
            bg="#D9C7BD",
            fg="#7A5C51",
            font=("Georgia", 12, "bold"),
            width=12,
            command=self.show_all_books
        ).place(x=80, y=230)

        # ================= COPY TABLE =================
        self.copy_tree = ttk.Treeview(
            self,
            columns=("Barcode", "Shelf", "Status"),
            show="headings",
            height=3
        )

        for col, w in [("Barcode", 100), ("Shelf", 120), ("Status", 100)]:
            self.copy_tree.column(col, width=w)
            self.copy_tree.heading(col, text=col)

        self.copy_tree.place(x=430, y=210, width=420, height=100)

        # ================= RESERVE =================
        tk.Button(
            self,
            text="RESERVE",
            bg="#D9C7BD",
            fg="#7A5C51",
            font=("Georgia", 12, "bold"),
            width=12,
            command=self.reserve_selected_copy
        ).place(x=720, y=320)

        # ================= MY RESERVATIONS =================
        self.my_tree = ttk.Treeview(
            self,
            columns=("Book", "Date", "Status"),
            show="headings",
            height=3
        )

        for col, w in [("Book", 200), ("Date", 150), ("Status", 120)]:
            self.my_tree.column(col, width=w)
            self.my_tree.heading(col, text=col)

        self.my_tree.place(x=300, y=360, width=520, height=120)


        self.load_comboboxes()

        self.load_my_reservations()

    # ======================================================
    # COMBOBOX DOLDUR
    # ======================================================
    def load_comboboxes(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT DISTINCT Title FROM Books")
        self.book_entry["values"] = [r[0] for r in cursor.fetchall()]

        cursor.execute("SELECT DISTINCT FullName FROM Authors")
        self.author_entry["values"] = [r[0] for r in cursor.fetchall()]

        cursor.execute("SELECT DISTINCT PublicationYear FROM Books")
        self.year_entry["values"] = [r[0] for r in cursor.fetchall()]

        cursor.execute("SELECT CategoryName FROM Categories")
        self.category_entry["values"] = [r[0] for r in cursor.fetchall()]

        cursor.execute("SELECT PublisherName FROM Publishers")
        self.publisher_entry["values"] = [r[0] for r in cursor.fetchall()]

    # ======================================================
    # ENTER → KİTAP BUL
    # ======================================================
    def show_all_books(self):
        title = self.book_entry.get().strip()
        author = self.author_entry.get().strip()
        year = self.year_entry.get().strip()
        category = self.category_entry.get().strip()
        publisher = self.publisher_entry.get().strip()

        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT DISTINCT B.BookID
            FROM Books B
            LEFT JOIN BookAuthors BA ON BA.BookID = B.BookID
            LEFT JOIN Authors A ON A.AuthorID = BA.AuthorID
            LEFT JOIN Categories C ON C.CategoryID = B.CategoryID
            LEFT JOIN Publishers P ON P.PublisherID = B.PublisherID
            WHERE 1=1
        """

        params = []

        if title:
            query += " AND B.Title LIKE ?"
            params.append(f"%{title}%")

        if author:
            query += " AND A.FullName LIKE ?"
            params.append(f"%{author}%")

        if year:
            query += " AND B.PublicationYear = ?"
            params.append(year)

        if category:
            query += " AND C.CategoryName LIKE ?"
            params.append(f"%{category}%")

        if publisher:
            query += " AND P.PublisherName LIKE ?"
            params.append(f"%{publisher}%")

        cursor.execute(query, params)
        row = cursor.fetchone()

        if not row:
            messagebox.showerror("Error", "Book not found.")
            return

        self.load_available_copies(row[0])

    # ======================================================
    # COPY LİSTELE
    # ======================================================
    def load_available_copies(self, book_id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                BC.Barcode,
                S.ShelfName,
                BC.Status
            FROM BookCopies BC
            JOIN Shelves S ON BC.ShelfID = S.ShelfID
            WHERE BC.BookID = ?
              AND BC.Status = 'Available'
        """, (book_id,))

        rows = cursor.fetchall()

        # Tree temizle
        for item in self.copy_tree.get_children():
            self.copy_tree.delete(item)

        if not rows:
            messagebox.showinfo(
                "Not Available",
                "The book you searched for has no available copies."
            )
            return

        for row in rows:
            clean_row = []
            for val in row:
                if isinstance(val, str):
                    val = val.replace("(", "").replace(")", "").replace("'", "").strip()
                clean_row.append(val)

            self.copy_tree.insert("", "end", values=clean_row)

        self.selected_book_id = book_id

    # ======================================================
    # ÜYELİK LİMİT KONTROLÜ
    # ======================================================
    def check_membership_limit(self):
        """
        Active + ExtensionRequested loans + Pending reservations
        toplamı membership limitini aşmamalı
        """
        conn = get_connection()
        cursor = conn.cursor()


        cursor.execute("""
            SELECT MT.TypeName, MT.MaxLoanCount
            FROM UserMemberships UM
            JOIN MembershipTypes MT ON UM.MembershipTypeID = MT.MembershipTypeID
            WHERE UM.UserID = ?
              AND (UM.EndDate IS NULL OR UM.EndDate >= GETDATE())
        """, (self.user_id,))

        membership_row = cursor.fetchone()

        if not membership_row:
            return False, "Active membership not found!"

        membership_type, max_books = membership_row


        cursor.execute("""
            SELECT COUNT(*)
            FROM Loans
            WHERE UserID = ?
              AND Status IN ('Active', 'ExtensionRequested')
        """, (self.user_id,))

        active_loans = cursor.fetchone()[0]


        cursor.execute("""
            SELECT COUNT(*)
            FROM Reservations
            WHERE UserID = ?
              AND Status = 'Pending'
        """, (self.user_id,))

        pending_reservations = cursor.fetchone()[0]


        total_items = active_loans + pending_reservations

        if total_items >= max_books:
            return False, (
                f"You have reached your membership limit!\n\n"
                f"📚 Membership Type: {membership_type}\n"
                f"📊 Maximum Allowed: {max_books} books\n\n"
                f"Current Status:\n"
                f"  • Active Loans: {active_loans}\n"
                f"  • Pending Reservations: {pending_reservations}\n"
                f"  • Total: {total_items}/{max_books}\n\n"
                f"Please return a book or wait for a reservation to be processed."
            )

        remaining = max_books - total_items
        return True, (
            f"Reservation successful!\n\n"
            f" Membership: {membership_type}\n"
            f" Usage: {total_items + 1}/{max_books}\n"
            f" Remaining slots: {remaining - 1}"
        )

    # ======================================================
    # RESERVE (ÜYELİK KONTROLÜ EKLENDİ)
    # ======================================================
    def reserve_selected_copy(self):
        selected = self.copy_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a copy first.")
            return

        #  ÜYELİK LİMİT KONTROLÜ
        can_reserve, message = self.check_membership_limit()

        if not can_reserve:
            messagebox.showerror("Membership Limit Exceeded", message)
            return

        conn = get_connection()
        cursor = conn.cursor()

        #  Aynı kitap için zaten rezervasyon var mı?
        cursor.execute("""
            SELECT 1
            FROM Reservations
            WHERE UserID = ?
              AND BookID = ?
              AND Status IN ('Pending', 'Completed')
        """, (self.user_id, self.selected_book_id))

        if cursor.fetchone():
            messagebox.showerror(
                "Error",
                "You already have a reservation for this book."
            )
            return

        #  Rezervasyon oluştur
        cursor.execute("""
            INSERT INTO Reservations
            (BookID, UserID, ReservationDate, ExpiryDate, Status)
            VALUES (?, ?, GETDATE(), DATEADD(day, 3, GETDATE()), 'Pending')
        """, (self.selected_book_id, self.user_id))

        conn.commit()
        messagebox.showinfo("Success", message)

        self.load_my_reservations()

    # ======================================================
    # MY RESERVATIONS
    # ======================================================
    def load_my_reservations(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT B.Title, R.ReservationDate, R.Status
            FROM Reservations R
            JOIN Books B ON R.BookID = B.BookID
            WHERE R.UserID = ?
        """, (self.user_id,))

        for item in self.my_tree.get_children():
            self.my_tree.delete(item)

        for row in cursor.fetchall():
            clean_row = []
            for val in row:
                if isinstance(val, str):
                    val = val.replace("(", "").replace(")", "").replace("'", "").strip()
                clean_row.append(val)

            self.my_tree.insert("", "end", values=clean_row)


# ================= STANDALONE TEST =================
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x500")
    root.title("Reservation Test")

    root.go_back = lambda: print("BACK (test mode)")

    ReservationWindow(root, user_id=1).pack(fill="both", expand=True)
    root.mainloop()