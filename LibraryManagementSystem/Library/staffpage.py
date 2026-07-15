import tkinter as tk
from PIL import Image, ImageTk


class StaffDashboard(tk.Frame):
    def __init__(self, master, user_id, fullname="STAFF"):
        super().__init__(master)

        self.master = master
        self.user_id = user_id
        self.fullname = fullname

        # ==== BACKGROUND ====
        bg = Image.open("staffpage.png")   # PNG'ni buraya koyuyorsun
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)



        self.bg_label = tk.Label(self, image=self.bg_img)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # --- NOW CREATE UI ELEMENTS ---
        # BACK BUTTON (visible now)
        self.back_btn = tk.Button(
            self,
            text="← BACK",
            bg="#C9B09A",
            fg="black",
            font=("Georgia", 12, "bold"),
            relief="flat",
            command=self.master.show_login
        )
        self.back_btn.place(x=20, y=20)

        # ==== STAFF HEADER ====
        tk.Label(
            self,
            text=f"WELCOME {self.fullname.upper()}",
            font=("Georgia", 20, "bold"),
            bg="#F7F1DF",
            fg="#3A2F2A"
        ).place(x=260, y=40)

        # ===== BUTTON STYLE =====
        BTN_X = 325
        BTN_WIDTH = 18

        # ================================
        #  Search Book
        # ================================
        tk.Button(
            self,
            text="Search Book",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: self.master.show_search_book(self.user_id)
        ).place(x=BTN_X, y=110)

        # ================================
        #  Reservations (Staff Version)
        # ================================
        tk.Button(
            self,
            text="Reservations",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: self.master.show_staff_reservations(self.user_id)
        ).place(x=BTN_X, y=170)

        # ================================
        #  Loans (Staff Version)
        # ================================
        tk.Button(
            self,
            text="Loans",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: self.master.show_loan_extensions(self.user_id)
        ).place(x=BTN_X, y=230)

        # ================================
        #  Users
        # ================================
        tk.Button(
            self,
            text="Users",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: self.master.show_staff_member_page()
        ).place(x=BTN_X, y=290)

        # ================================
        #  Books
        # ================================
        tk.Button(
            self,
            text="Books",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: self.master.show_new_book_registration()
        ).place(x=BTN_X, y=350)

        # ================================
        #  Edit Profile
        # ================================
        tk.Button(
            self,
            text="Edit Profile",
            font=("Georgia", 14, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=BTN_WIDTH,
            command=lambda: self.master.show_edit_profile(self.user_id)
        ).place(x=BTN_X, y=410)

        # ================================
        #  BACK BUTTON
        # ================================


# ===============================================================
# STANDALONE TEST MODE  (tek çalıştırmak için)
# ===============================================================
# ===============================================================
# STANDALONE TEST MODE  (tek çalıştırmak için DOĞRU ÇÖZÜM)
# ===============================================================
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x500")
    root.title("Staff Test Window")

    # Dummy özellikler root'a ekleniyor
    root.show_search_book = lambda uid: print("search")
    root.show_staff_reservations = lambda uid: print("reservations")
    root.show_staff_loans = lambda uid: print("loans")
    root.show_users_page = lambda: print("users")
    root.show_books_page = lambda: print("books")
    root.show_edit_profile = lambda uid: print("edit profile")
    root.go_back = lambda: print("back")

    app = StaffDashboard(root, user_id=1, fullname="TEST STAFF")
    app.pack(fill="both", expand=True)

    root.mainloop()
