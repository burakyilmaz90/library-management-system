import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
from database import get_connection


def normalize_title(title: str) -> str:
    return (
        title.lower()
        .replace(" ", "")
        .replace("ç", "c").replace("ğ", "g")
        .replace("ı", "i").replace("ö", "o")
        .replace("ş", "s").replace("ü", "u")
    )


class NewBookRegistration(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.book_id = None

        # ================= BACKGROUND =================
        bg = Image.open("newbook.png")
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ================= BACK BUTTON =================
        tk.Button(
            self, text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD", fg="#3A2F2A",
            width=8,
            command=self.master.go_back
        ).place(x=20, y=20)

        # ================= FETCH =================
        tk.Button(
            self, text="FETCH",
            font=("Georgia", 11, "bold"),
            bg="#BFAAA0",
            command=self.fetch_book_by_isbn
        ).place(x=430, y=100)

        # ================= ENTRIES =================
        self.isbn_entry = self._make_entry(170, 100)
        self.title_entry = self._make_entry(170, 180)
        self.year_entry = self._make_entry(250, 220)
        self.pages_entry = self._make_entry(180, 260)

        self.author_entry = self._make_entry(170, 350)
        self.publisher_entry = self._make_entry(170, 390)
        self.category_entry = self._make_entry(170, 430)

        # ================= SHELF COMBO =================
        self.shelf_var = tk.StringVar()
        self.shelf_combo = ttk.Combobox(
            self, textvariable=self.shelf_var,
            state="readonly", width=23
        )
        self.shelf_combo.place(x=640, y=140, height=28)
        self.load_shelves()

        # ================= BUTTONS =================
        tk.Button(
            self, text="COPY NEW BOOK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            width=18,
            command=self.add_copy
        ).place(x=440, y=405)

        tk.Button(
            self, text="SAVE NEW BOOK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            width=18,
            command=self.save_new_book
        ).place(x=440, y=455)

    # =================================================
    def _make_entry(self, x, y, w=28):
        e = tk.Entry(self, width=w, font=("Arial", 12), bg="#E6E6E6", bd=0)
        e.place(x=x, y=y, height=28)
        return e

    # =================================================
    def load_shelves(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ShelfName FROM Shelves")
        shelves = [r[0] for r in cursor.fetchall()]
        self.shelf_combo["values"] = shelves
        if shelves:
            self.shelf_combo.current(0)

    # =================================================
    def fetch_book_by_isbn(self):
        isbn = self.isbn_entry.get().strip()
        if not isbn:
            messagebox.showerror("Error", "Enter ISBN!")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT BookID, Title, PublicationYear
            FROM Books
            WHERE ISBN = ?
        """, (isbn,))
        row = cursor.fetchone()

        if not row:
            messagebox.showerror("Error", "Book not found!")
            return

        self.book_id, title, year = row

        self.title_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)

        self.title_entry.insert(0, title)
        self.year_entry.insert(0, year or "")

    # =================================================
    def add_copy(self):
        if not self.book_id:
            messagebox.showerror("Error", "Fetch or save a book first!")
            return

        shelf_name = self.shelf_var.get()
        if not shelf_name:
            messagebox.showerror("Error", "Select shelf!")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT ShelfID FROM Shelves WHERE ShelfName = ?",
            (shelf_name,)
        )
        shelf_id = cursor.fetchone()[0]

        cursor.execute(
            "SELECT Title FROM Books WHERE BookID = ?",
            (self.book_id,)
        )
        title = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM BookCopies WHERE BookID = ?",
            (self.book_id,)
        )
        copy_no = cursor.fetchone()[0] + 1

        barcode = f"BC-{normalize_title(title)}-{copy_no}"

        cursor.execute("""
            INSERT INTO BookCopies
            (BookID, ShelfID, Barcode, AcquisitionDate, Status)
            VALUES (?, ?, ?, GETDATE(), 'Available')
        """, (self.book_id, shelf_id, barcode))

        conn.commit()

        messagebox.showinfo(
            "Success",
            f"Copy created!\nBarcode: {barcode}"
        )

    # =================================================
    def save_new_book(self):
        isbn = self.isbn_entry.get().strip()
        title = self.title_entry.get().strip()
        year = self.year_entry.get().strip()

        author = self.author_entry.get().strip()
        publisher = self.publisher_entry.get().strip()
        category = self.category_entry.get().strip()
        shelf_name = self.shelf_var.get()

        if not all([isbn, title, author, publisher, category, shelf_name]):
            messagebox.showerror("Error", "All fields required!")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM Books WHERE ISBN=?", (isbn,))
        if cursor.fetchone():
            messagebox.showerror("Error", "ISBN already exists!")
            return

        cursor.execute(
            "SELECT ShelfID FROM Shelves WHERE ShelfName=?",
            (shelf_name,)
        )
        shelf_id = cursor.fetchone()[0]

        cursor.execute(
            "INSERT INTO Authors (FullName) OUTPUT INSERTED.AuthorID VALUES (?)",
            (author,)
        )
        author_id = cursor.fetchone()[0]

        cursor.execute(
            "INSERT INTO Publishers (PublisherName) OUTPUT INSERTED.PublisherID VALUES (?)",
            (publisher,)
        )
        publisher_id = cursor.fetchone()[0]

        cursor.execute(
            "INSERT INTO Categories (CategoryName) OUTPUT INSERTED.CategoryID VALUES (?)",
            (category,)
        )
        category_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO Books
            (Title, ISBN, PublisherID, CategoryID, PublicationYear)
            OUTPUT INSERTED.BookID
            VALUES (?, ?, ?, ?, ?)
        """, (title, isbn, publisher_id, category_id, year or None))

        self.book_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO BookAuthors (BookID, AuthorID)
            VALUES (?, ?)
        """, (self.book_id, author_id))

        conn.commit()
        messagebox.showinfo("Success", "Book saved!")

# =====================================================
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x500")
    root.title("New Book Registration")

    root.go_back = lambda: print("BACK")

    NewBookRegistration(root).pack(fill="both", expand=True)
    root.mainloop()
