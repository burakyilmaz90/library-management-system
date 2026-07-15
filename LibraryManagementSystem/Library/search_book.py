import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from database import get_connection


class SearchBookWindow(tk.Frame):
    def __init__(self, master, user_id):
        super().__init__(master)
        self.master = master
        self.user_id = user_id

        # ================= STYLE FIX =================
        style = ttk.Style()
        style.theme_use("default")

        style.configure("Treeview", font=("Arial", 10), rowheight=22)
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        # =============================================

        # BACKGROUND
        bg = Image.open("searchbook.png")
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # BACK BUTTON
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=8,
            command=self.master.go_back
        ).place(x=20, y=20)

        # COORDINATES
        X = 190
        Y = 110
        STEP = 33

        # ===== COMBOBOX =====
        self.book_entry = ttk.Combobox(self, width=23, state="normal")
        self.book_entry.place(x=X, y=Y)

        self.author_entry = ttk.Combobox(self, width=23, state="normal")
        self.author_entry.place(x=X, y=Y + STEP)

        self.year_entry = ttk.Combobox(self, width=23, state="normal")
        self.year_entry.place(x=X, y=Y + STEP * 2)

        self.category_entry = ttk.Combobox(self, width=23, state="normal")
        self.category_entry.place(x=X, y=Y + STEP * 3)

        self.publisher_entry = ttk.Combobox(self, width=23, state="normal")
        self.publisher_entry.place(x=X, y=Y + STEP * 4)

        # BUTTONS
        tk.Button(
            self,
            text="SHOW ALL BOOKS",
            width=18,
            bg="#D9C7BD",
            font=("Georgia", 12, "bold"),
            command=self.show_all_books
        ).place(x=600, y=90)

        tk.Button(
            self,
            text="SEARCH",
            width=12,
            bg="#D9C7BD",
            font=("Georgia", 12, "bold"),
            command=self.search_books
        ).place(x=630, y=140)

        # ================= TREEVIEW =================
        self.tree = ttk.Treeview(
            self,
            columns=("Title", "Author", "Year", "Category", "Publisher", "Status"),
            show="headings"
        )

        self.tree.heading("Title", text="Book Name")
        self.tree.heading("Author", text="Author")
        self.tree.heading("Year", text="Year")
        self.tree.heading("Category", text="Category")
        self.tree.heading("Publisher", text="Publisher")
        self.tree.heading("Status", text="Available")

        self.tree.column("Title", width=170, anchor="w", stretch=False)
        self.tree.column("Author", width=130, anchor="w", stretch=False)
        self.tree.column("Year", width=60, anchor="center", stretch=False)
        self.tree.column("Category", width=110, anchor="w", stretch=False)
        self.tree.column("Publisher", width=130, anchor="w", stretch=False)
        self.tree.column("Status", width=70, anchor="center", stretch=False)

        self.tree.place(x=60, y=350, width=670, height=120)
        # =============================================


        self.load_comboboxes()

    # ======================================================
    def load_comboboxes(self):
        try:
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

        except Exception as e:
            messagebox.showerror("Combobox Load Error", str(e))

    # ======================================================
    def show_all_books(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT 
                    B.Title,
                    ISNULL(A.FullName, '') AS AuthorName,
                    B.PublicationYear,
                    ISNULL(C.CategoryName, '') AS CategoryName,
                    ISNULL(P.PublisherName, '') AS PublisherName,
                    CASE 
                        WHEN EXISTS (
                            SELECT 1 
                            FROM BookCopies bc 
                            WHERE bc.BookID = B.BookID 
                              AND bc.Status = 'Available'
                        )
                        THEN 'YES'
                        ELSE 'NO'
                    END AS Available
                FROM Books B
                LEFT JOIN BookAuthors BA ON BA.BookID = B.BookID
                LEFT JOIN Authors A ON A.AuthorID = BA.AuthorID
                LEFT JOIN Categories C ON C.CategoryID = B.CategoryID
                LEFT JOIN Publishers P ON P.PublisherID = B.PublisherID
            """)

            self.update_tree(cursor.fetchall())

        except Exception as e:
            messagebox.showerror("Show All Books Error", str(e))

    # ======================================================
    def search_books(self):
        title = self.book_entry.get().strip()
        author = self.author_entry.get().strip()
        year = self.year_entry.get().strip()
        category = self.category_entry.get().strip()
        publisher = self.publisher_entry.get().strip()

        query = """
            SELECT 
                B.Title,
                A.FullName,
                B.PublicationYear,
                C.CategoryName,
                P.PublisherName,
                CASE 
                    WHEN EXISTS (
                        SELECT 1 FROM BookCopies bc 
                        WHERE bc.BookID = B.BookID AND bc.Status='Available'
                    )
                    THEN 'YES'
                    ELSE 'NO'
                END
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

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)

        self.update_tree(cursor.fetchall())

    # ======================================================
    def update_tree(self, rows):
        self.tree.delete(*self.tree.get_children())

        for row in rows:
            clean_row = []
            for val in row:
                if isinstance(val, str):
                    val = val.strip()
                clean_row.append(val)

            self.tree.insert("", "end", values=clean_row)


# ================= STANDALONE TEST =================
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x500")
    root.go_back = lambda: print("BACK")
    SearchBookWindow(root, 1).pack(fill="both", expand=True)
    root.mainloop()
