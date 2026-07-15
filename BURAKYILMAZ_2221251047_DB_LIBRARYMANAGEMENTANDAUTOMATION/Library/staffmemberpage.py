import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from database import get_connection


class StaffMemberPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        self._nav_args = ()


        # ===== BACKGROUND =====
        bg = Image.open("staffmember.png")
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        self.bg_label = tk.Label(self, image=self.bg_img)
        self.bg_label.place(x=0, y=0)

        # ===== BACK BUTTON =====
        self.back_btn = tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=8,
            command=self.master.go_back
        )
        self.back_btn.place(x=20, y=20)
        self.back_btn.lift()

        # ===== COORDS =====
        LABEL_X = 200
        ENTRY_X = 330
        Y = 150
        GAP = 47

        # ===== MEMBER ID INPUT =====
        self.member_id_entry = tk.Entry(self, width=18, font=("Arial", 12))
        self.member_id_entry.place(x=ENTRY_X, y=105)

        tk.Button(
            self,
            text="ENTRY",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            command=self.fetch_member
        ).place(x=500, y=100)

        # ===== ENTRY FIELDS =====
        self.name_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.surname_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.birth_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.gender_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.phone_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.dept_entry = tk.Entry(self, width=25, font=("Arial", 12))
        self.email_entry = tk.Entry(self, width=25, font=("Arial", 12))

        self.name_entry.place(x=ENTRY_X, y=Y)
        self.surname_entry.place(x=ENTRY_X, y=Y + GAP)
        self.birth_entry.place(x=ENTRY_X, y=Y + GAP * 2)
        self.gender_entry.place(x=ENTRY_X, y=Y + GAP * 3)
        self.phone_entry.place(x=ENTRY_X, y=Y + GAP * 4)
        self.dept_entry.place(x=ENTRY_X, y=Y + GAP * 5)
        self.email_entry.place(x=ENTRY_X, y=Y + GAP * 6)

        # ===== RIGHT-SIDE BUTTONS =====
        tk.Button(
            self,
            text="MEMBER LOANS",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=18,
            command=self.show_member_loans
        ).place(x=600, y=230)

        tk.Button(
            self,
            text="EDIT MEMBER",
            font=("Georgia", 14, "bold"),
            bg="#EADBC8",
            fg="#3A2F2A",
            width=18,
            command=self.edit_member
        ).place(x=600, y=290)

        tk.Button(
            self,
            text="PASSIVE THE MEMBER",
            font=("Georgia", 14, "bold"),
            bg="#C76F6F",
            fg="white",
            width=18,
            command=self.delete_member
        ).place(x=600, y=350)

    # ====================================================
    #                    MEMBER FETCH
    # ====================================================
    def fetch_member(self):
        member_id = self.member_id_entry.get().strip()

        if not member_id:
            messagebox.showerror("Error", "Enter a Member ID!")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT FullName, BirthDate, Gender, Phone, DepartmentID, Email
            FROM Users
            WHERE UserID = ?
        """, (member_id,))

        row = cursor.fetchone()

        if not row:
            messagebox.showerror("Error", "Member not found!")
            return

        fullname, birth, gender, phone, dept, email = row

        if " " in fullname:
            name, surname = fullname.split(" ", 1)
        else:
            name, surname = fullname, ""

        self.name_entry.delete(0, tk.END)
        self.surname_entry.delete(0, tk.END)
        self.birth_entry.delete(0, tk.END)
        self.gender_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.dept_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)

        self.name_entry.insert(0, name)
        self.surname_entry.insert(0, surname)
        self.birth_entry.insert(0, birth or "")
        self.gender_entry.insert(0, gender or "")
        self.phone_entry.insert(0, phone or "")
        self.dept_entry.insert(0, dept or "")
        self.email_entry.insert(0, email or "")

    # ====================================================
    #                    MEMBER LOANS
    # ====================================================
    def show_member_loans(self):
        member_id = self.member_id_entry.get().strip()
        if not member_id:
            messagebox.showerror("Error", "Enter a Member ID!")
            return

        self.master.show_member_loans(member_id)

    # ====================================================
    #                    EDIT MEMBER
    # ====================================================
    def edit_member(self):
        member_id = self.member_id_entry.get().strip()
        if not member_id:
            messagebox.showerror("Error", "Enter a Member ID!")
            return

        self.master.show_edit_profile(member_id)

    # ====================================================
    #                    DELETE MEMBER
    # ====================================================
    def delete_member(self):
        member_id = self.member_id_entry.get().strip()

        if not member_id:
            messagebox.showerror("Error", "Enter a Member ID!")
            return

        conn = get_connection()
        cursor = conn.cursor()

        confirm = messagebox.askyesno(
            "Confirm",
            "This member will be deactivated.\nDo you want to continue?"
        )
        if not confirm:
            return

        cursor.execute(
            "UPDATE Users SET IsActive=0 WHERE UserID=?",
            (member_id,)
        )
        conn.commit()

        messagebox.showinfo(
            "Success",
            "Member has been deactivated successfully."
        )
        self.clear_fields()

    # ====================================================
    #                     CLEAR FIELDS
    # ====================================================
    def clear_fields(self):
        self.member_id_entry.delete(0, tk.END)
        self.name_entry.delete(0, tk.END)
        self.surname_entry.delete(0, tk.END)
        self.birth_entry.delete(0, tk.END)
        self.gender_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.dept_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x500")
    root.title("Test - Staff Member Page")

    root.go_back = lambda: print("BACK")
    root.show_member_loans = lambda member_id: print("Show loans for:", member_id)
    root.show_edit_profile = lambda member_id: print("Edit member:", member_id)

    page = StaffMemberPage(root)
    page.pack(fill="both", expand=True)

    root.mainloop()
