import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from database import get_connection


class ReservationManagement(tk.Frame):
    def __init__(self, master, staff_id):
        super().__init__(master)
        self.master = master
        self.staff_id = staff_id

        # ================= BACKGROUND =================
        bg = Image.open("reservationmanagement.png")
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

        # ================= BUTTONS =================
        tk.Button(
            self,
            text="ACCEPT",
            font=("Georgia", 12, "bold"),
            bg="#81C784",
            fg="white",
            width=18,
            command=self.accept_reservation
        ).place(x=80, y=90)

        tk.Button(
            self,
            text="REJECT",
            font=("Georgia", 12, "bold"),
            bg="#E57373",
            fg="white",
            width=18,
            command=self.reject_reservation
        ).place(x=330, y=90)

        tk.Button(
            self,
            text="SHOW ALL",
            font=("Georgia", 12, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            width=14,
            command=self.load_pending_reservations
        ).place(x=540, y=90)


        columns = ("Book", "Member", "ResDate", "Expiry", "Avail", "OK")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=10)
        self.tree.place(x=60, y=150, width=780, height=300)

        self.tree.heading("Book", text="Book Title")
        self.tree.heading("Member", text="Member")
        self.tree.heading("ResDate", text="Res. Date")
        self.tree.heading("Expiry", text="Expiry")
        self.tree.heading("Avail", text="Avail")
        self.tree.heading("OK", text="OK?")

        self.tree.column("Book", width=180)
        self.tree.column("Member", width=150)
        self.tree.column("ResDate", width=110)
        self.tree.column("Expiry", width=110)
        self.tree.column("Avail", width=70, anchor="center")
        self.tree.column("OK", width=60, anchor="center")

        self.load_pending_reservations()

    # =====================================================
    # LOAD ONLY PENDING RESERVATIONS
    # =====================================================
    def load_pending_reservations(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                R.ReservationID,
                B.Title,
                U.FullName,
                R.ReservationDate,
                R.ExpiryDate,
                B.BookID
            FROM Reservations R
            JOIN Users U ON R.UserID = U.UserID
            JOIN Books B ON R.BookID = B.BookID
            WHERE R.Status = 'Pending'
        """)

        rows = cursor.fetchall()
        self.tree.delete(*self.tree.get_children())

        cursor.execute("SELECT GETDATE()")
        now = cursor.fetchone()[0]

        for res_id, title, member, rdate, expiry, book_id in rows:
            cursor.execute("""
                SELECT COUNT(*)
                FROM BookCopies
                WHERE BookID = ? AND Status = 'Available'
            """, (book_id,))
            avail = cursor.fetchone()[0]

            ok_status = "NO" if expiry < now else "YES"

            self.tree.insert(
                "",
                "end",
                iid=str(res_id),
                values=(title, member, str(rdate), str(expiry), avail, ok_status)
            )

    # =====================================================
    # ACCEPT → CREATE LOAN
    # =====================================================


    def accept_reservation(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a reservation first!")
            return

        res_id = int(selected[0])
        conn = get_connection()

        try:
            cursor = conn.cursor()

            #  Reservation bilgisi
            cursor.execute("""
                SELECT BookID, UserID, Status
                FROM Reservations
                WHERE ReservationID = ?
            """, (res_id,))
            row = cursor.fetchone()

            if not row:
                messagebox.showerror("Error", "Reservation not found!")
                return

            book_id, user_id, status = row

            if status != "Pending":
                messagebox.showwarning("Warning", "Reservation already processed.")
                return

            # Aktif membership → MaxLoanDays
            cursor.execute("""
                SELECT TOP 1 MT.MaxLoanDays
                FROM UserMemberships UM
                JOIN MembershipTypes MT
                    ON UM.MembershipTypeID = MT.MembershipTypeID
                WHERE UM.UserID = ?
                  AND UM.EndDate IS NULL
                ORDER BY UM.StartDate DESC
            """, (user_id,))
            m_row = cursor.fetchone()

            if not m_row:
                messagebox.showerror(
                    "Error",
                    "User does not have an active membership."
                )
                return

            max_loan_days = m_row[0]

            #  Available copy
            cursor.execute("""
                SELECT TOP 1 CopyID
                FROM BookCopies
                WHERE BookID = ?
                  AND Status = 'Available'
            """, (book_id,))
            copy = cursor.fetchone()

            if not copy:
                messagebox.showerror("Error", "No available copy for this book!")
                return

            copy_id = copy[0]

            #DueDate = MaxLoanDays
            cursor.execute("""
                SELECT DATEADD(day, ?, GETDATE())
            """, (max_loan_days,))
            due_date = cursor.fetchone()[0]

            #  Loan oluştur
            cursor.execute("""
                INSERT INTO Loans
                    (CopyID, UserID, LoanDate, DueDate, Status, ProcessedByUserID)
                VALUES
                    (?, ?, GETDATE(), ?, 'Active', ?)
            """, (copy_id, user_id, due_date, self.staff_id))

            #  Copy status
            cursor.execute("""
                UPDATE BookCopies
                SET Status = 'Loaned'
                WHERE CopyID = ?
            """, (copy_id,))

            #  Reservation status
            cursor.execute("""
                UPDATE Reservations
                SET Status = 'Accepted'
                WHERE ReservationID = ?
            """, (res_id,))

            conn.commit()
            messagebox.showinfo(
                "Success",
                "Reservation accepted and loan created."
            )
            self.load_pending_reservations()

        finally:
            conn.close()

    # =====================================================
    # REJECT → CANCEL RESERVATION
    # =====================================================
    def reject_reservation(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a reservation first!")
            return

        res_id = int(selected[0])
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE Reservations
            SET Status = 'Cancelled'
            WHERE ReservationID = ?
        """, (res_id,))

        conn.commit()
        messagebox.showinfo("Success", "Reservation cancelled.")
        self.load_pending_reservations()


# ================= TEST MODE =================
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x500")
    root.title("Reservation Management - Test")
    root.go_back = lambda: print("BACK")

    ReservationManagement(root, staff_id=1).pack(fill="both", expand=True)
    root.mainloop()
