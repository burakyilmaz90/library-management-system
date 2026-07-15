import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from Library.database import get_connection


class MemberDashboard(tk.Frame):
    def __init__(self, master, user_id, fullname="USER"):
        super().__init__(master)

        self.master = master
        self.user_id = user_id
        self.fullname = fullname

        # ==== BACKGROUND ====
        bg = Image.open("memberinfos.png")
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0, relwidth=1, relheight=1)

        # ==== BACK BUTTON (GO TO LOGIN) ====
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=8,
            command=self.master.show_login
        ).place(x=20, y=20)

        # ==== WELCOME TEXT ====
        tk.Label(
            self,
            text=f"WELCOME {self.fullname.upper()}",
            font=("Georgia", 20, "bold"),
            bg="#F7F1DF",
            fg="#3A2F2A"
        ).place(x=245, y=40)

        # ==== FINE WARNING LABEL (BAŞTA GİZLİ) ====
        self.fine_warning_label = tk.Label(
            self,
            text="",
            font=("Georgia", 11, "bold"),
            bg="#C0392B",   # kırmızı
            fg="white",
            padx=10,
            pady=5
        )
        self.fine_warning_label.place(x=200, y=90)
        self.fine_warning_label.place_forget()

        # ==== BUTTON POSITIONS ====
        BTN_X = 340
        BTN_WIDTH = 18

        # SEARCH BOOK
        tk.Button(
            self,
            text="Search Book",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: master.show_search_book(self.user_id)
        ).place(x=BTN_X, y=150)

        tk.Button(
            self,
            text="PAY THE FINE",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: master.show_search_payment(self.user_id)
        ).place(x=600, y=150)

        # RESERVATION
        tk.Button(
            self,
            text="Reservation",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: master.show_reservation(self.user_id)
        ).place(x=BTN_X, y=235)

        # LOANS
        tk.Button(
            self,
            text="Loans",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: master.show_loans(self.user_id)
        ).place(x=BTN_X, y=320)

        # EDIT PROFILE
        tk.Button(
            self,
            text="Edit Profile",
            font=("Georgia", 14, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: master.show_edit_profile(self.user_id)
        ).place(x=BTN_X, y=400)


        self.check_unpaid_fines()

    # =====================================
    # UNPAID FINE CHECK
    # =====================================
    def check_unpaid_fines(self):
        conn = get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT SUM(F.Amount)
                FROM Fines F
                JOIN Loans L ON F.LoanID = L.LoanID
                WHERE L.UserID = ?
                  AND F.IsPaid = 0
            """, (self.user_id,))

            total_fine = cursor.fetchone()[0]

            if total_fine and total_fine > 0:
                self.fine_warning_label.config(
                    text=f"⚠ You have unpaid fines! Total: {total_fine} ₺"
                )
                self.fine_warning_label.place(x=500, y=90)

        finally:
            conn.close()


# =====================================================
# Standalone Test Mode
# =====================================================
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x500")

    def dummy_go_back():
        print("BACK (test modunda)")

    root.show_login = dummy_go_back
    root.show_search_book = lambda x: print("Search Book", x)
    root.show_reservation = lambda x: print("Reservation", x)
    root.show_loans = lambda x: print("Loans", x)
    root.show_edit_profile = lambda x: print("Edit Profile", x)

    app = MemberDashboard(root, user_id=1, fullname="Test User")
    app.pack(fill="both", expand=True)

    root.mainloop()
