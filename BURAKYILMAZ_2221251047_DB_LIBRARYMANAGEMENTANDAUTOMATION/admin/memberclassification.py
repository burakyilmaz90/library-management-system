import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

from Library.database import get_connection


class MemberClassificationPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        self.selected_user_id = None
        self.selected_user_is_active = 0
        self.membership_types = {}  # TypeName -> MembershipTypeID

        # ================= BACKGROUND =================
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "memberclassification.png")  # png adını buna göre koy

        bg = Image.open(bg_path).resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ================= BACK BUTTON =================
        tk.Button(
            self,
            text="⟵ BACK",
            font=("PT Serif", 12, "bold"),
            bg="#E6D8CC",
            relief="flat",
            command=self.master.go_back
        ).place(x=30, y=25, width=120, height=35)

        # ================= SEARCH =================
        self.search_entry = tk.Entry(self, width=22, font=("PT Serif", 11))
        self.search_entry.place(x=145, y=105, width=200, height=26)
        self.search_entry.bind("<KeyRelease>", self.on_search_change)

        # ================= MEMBER LIST (Listbox) =================
        self.member_listbox = tk.Listbox(self, font=("PT Serif", 11), activestyle="none")
        self.member_listbox.place(x=55, y=170, width=300, height=290)
        self.member_listbox.bind("<<ListboxSelect>>", self.on_member_select)

        self.member_scroll = tk.Scrollbar(self, orient="vertical", command=self.member_listbox.yview)
        self.member_scroll.place(x=355, y=170, width=14, height=290)
        self.member_listbox.configure(yscrollcommand=self.member_scroll.set)

        # ================= MEMBER TYPE (Combobox) =================
        self.type_combo = ttk.Combobox(self, state="readonly", width=18)
        self.type_combo.place(x=500, y=105, width=180, height=26)
        self.type_combo.bind("<<ComboboxSelected>>", self.on_type_selected)

        # ================= MEMBER DETAILS =================
        # Sağ taraftaki gri kutular (senin tasarıma göre)
        self.lbl_member_details = tk.Label(self, text="—", font=("PT Serif", 11), bg="#D9D9D9")
        self.lbl_member_details.place(x=715, y=150, width=130, height=20)

        self.lbl_current_type = tk.Label(self, text="—", font=("PT Serif", 11), bg="#D9D9D9")
        self.lbl_current_type.place(x=715, y=180, width=130, height=20)

        self.lbl_assigned_type = tk.Label(self, text="—", font=("PT Serif", 11), bg="#D9D9D9")
        self.lbl_assigned_type.place(x=715, y=210, width=130, height=20)

        # ================= ACTIVITY SUMMARY =================
        self.lbl_active_loans = tk.Label(self, text="0", font=("PT Serif", 11), bg="#D9D9D9")
        self.lbl_active_loans.place(x=715, y=270, width=130, height=20)

        self.lbl_active_res = tk.Label(self, text="0", font=("PT Serif", 11), bg="#D9D9D9")
        self.lbl_active_res.place(x=715, y=300, width=130, height=20)

        self.lbl_unpaid_fines = tk.Label(self, text="0.00", font=("PT Serif", 11), bg="#D9D9D9")
        self.lbl_unpaid_fines.place(x=715, y=330, width=130, height=20)

        self.lbl_overdue_count = tk.Label(self, text="0", font=("PT Serif", 11), bg="#D9D9D9")
        self.lbl_overdue_count.place(x=715, y=360, width=130, height=20)

        self.lbl_lost_damage = tk.Label(self, text="0", font=("PT Serif", 11), bg="#D9D9D9")
        self.lbl_lost_damage.place(x=715, y=390, width=130, height=20)



        # ================= ASSIGN BUTTON =================
        self.assign_btn = tk.Button(
            self,
            text="ASSIGN TYPE",
            font=("PT Serif", 12, "bold"),
            bg="#E6D8CC",
            relief="flat",
            state="disabled",
            command=self.assign_type
        )
        self.assign_btn.place(x=715, y=450, width=160, height=30)


        # ============ INITIAL LOAD ============
        self.load_membership_types()
        self.load_members("")
        self.clear_right_panel()

    # ------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------
    def clear_right_panel(self):
        self.selected_user_id = None
        self.selected_user_is_active = 0

        self.lbl_member_details.config(text="—")
        self.lbl_current_type.config(text="—")
        self.lbl_assigned_type.config(text="—")

        self.lbl_active_loans.config(text="0")
        self.lbl_active_res.config(text="0")
        self.lbl_unpaid_fines.config(text="0.00")
        self.lbl_overdue_count.config(text="0")

        self.type_combo.set("")
        self.assign_btn.config(state="disabled")

    def money(self, val):
        try:
            return f"{float(val or 0):,.2f}"
        except Exception:
            return str(val)

    # ------------------------------------------------------------
    # Load membership types into combobox
    # ------------------------------------------------------------
    def load_membership_types(self):
        self.membership_types.clear()
        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Database connection failed.")
            return

        try:
            cur = conn.cursor()
            cur.execute("SELECT MembershipTypeID, TypeName FROM MembershipTypes ORDER BY TypeName")
            rows = cur.fetchall()
            type_names = []
            for mid, name in rows:
                self.membership_types[name] = mid
                type_names.append(name)

            self.type_combo["values"] = type_names
        finally:
            try:
                conn.close()
            except Exception:
                pass

    # ------------------------------------------------------------
    # Search handling
    # ------------------------------------------------------------
    def on_search_change(self, event=None):
        q = (self.search_entry.get() or "").strip()
        self.load_members(q)

    def load_members(self, search_text: str):
        """Fill left listbox with MEMBER role users."""
        self.member_listbox.delete(0, tk.END)

        conn = get_connection()
        if not conn:
            return

        try:
            cur = conn.cursor()
            like = f"%{search_text}%"
            cur.execute("""
                SELECT u.UserID, u.FullName, u.Email, u.IsActive
                FROM Users u
                JOIN Roles r ON r.RoleID = u.RoleID
                WHERE r.RoleName = 'MEMBER'
                  AND (u.FullName LIKE ? OR u.Email LIKE ?)
                ORDER BY u.FullName
            """, (like, like))

            self._member_index = []  # listbox index -> (UserID, IsActive, FullName, Email)
            for uid, fullname, email, is_active in cur.fetchall():
                tag = "" if is_active else " (inactive)"
                self.member_listbox.insert(tk.END, f"{fullname}{tag}")
                self._member_index.append((uid, is_active, fullname, email))

        finally:
            try:
                conn.close()
            except Exception:
                pass

    # ------------------------------------------------------------
    # Member selection -> populate right side
    # ------------------------------------------------------------
    def on_member_select(self, event=None):
        if not self.member_listbox.curselection():
            return
        idx = self.member_listbox.curselection()[0]
        uid, is_active, fullname, email = self._member_index[idx]

        self.selected_user_id = uid
        self.selected_user_is_active = int(is_active)

        # Details (example: show name)
        self.lbl_member_details.config(text=fullname)

        # Load current type
        current_type = self.get_current_membership_type(uid)
        self.lbl_current_type.config(text=current_type or "—")

        # Clear assigned preview (until user selects)
        self.lbl_assigned_type.config(text="—")
        self.type_combo.set("")

        # Activity summary
        self.load_activity_summary(uid)

        # Assign enabled only if active user
        self.assign_btn.config(state=("normal" if self.selected_user_is_active == 1 else "disabled"))

    def on_type_selected(self, event=None):
        val = self.type_combo.get()
        self.lbl_assigned_type.config(text=val if val else "—")

    # ------------------------------------------------------------
    # Current membership type
    # ------------------------------------------------------------
    def get_current_membership_type(self, user_id: int):
        conn = get_connection()
        if not conn:
            return None
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT TOP 1 mt.TypeName
                FROM UserMemberships um
                JOIN MembershipTypes mt ON mt.MembershipTypeID = um.MembershipTypeID
                WHERE um.UserID = ? AND um.EndDate IS NULL
                ORDER BY um.StartDate DESC
            """, (user_id,))
            row = cur.fetchone()
            return row[0] if row else None
        finally:
            try:
                conn.close()
            except Exception:
                pass

    # ------------------------------------------------------------
    # Activity summary metrics
    # ------------------------------------------------------------
    def load_activity_summary(self, user_id: int):
        conn = get_connection()
        if not conn:
            return

        try:
            cur = conn.cursor()

            # Active loans (ReturnDate NULL safest)
            cur.execute("""
                SELECT COUNT(*)
                FROM Loans
                WHERE UserID = ? AND ReturnDate IS NULL
            """, (user_id,))
            active_loans = cur.fetchone()[0] or 0

            # Active reservations (Pending)
            cur.execute("""
                SELECT COUNT(*)
                FROM Reservations
                WHERE UserID = ? AND Status = 'Pending'
            """, (user_id,))
            active_res = cur.fetchone()[0] or 0

            # Unpaid fines (sum)
            cur.execute("""
                SELECT COALESCE(SUM(f.Amount),0)
                FROM Fines f
                JOIN Loans l ON l.LoanID = f.LoanID
                WHERE l.UserID = ? AND f.IsPaid = 0
            """, (user_id,))
            unpaid_total = cur.fetchone()[0] or 0

            # Overdue count
            cur.execute("""
                SELECT COUNT(*)
                FROM Loans
                WHERE UserID = ?
                  AND ReturnDate IS NULL
                  AND DueDate < GETDATE()
            """, (user_id,))
            overdue_count = cur.fetchone()[0] or 0

            # Lost & Damage count (from fines)
            cur.execute("""
                SELECT COUNT(*)
                FROM Fines f
                JOIN Loans l ON l.LoanID = f.LoanID
                WHERE l.UserID = ? AND f.FineType IN ('Lost','Damage')
            """, (user_id,))
            lost_damage = cur.fetchone()[0] or 0

            self.lbl_active_loans.config(text=str(active_loans))
            self.lbl_active_res.config(text=str(active_res))
            self.lbl_unpaid_fines.config(text=self.money(unpaid_total))
            self.lbl_overdue_count.config(text=str(overdue_count))



        finally:
            try:
                conn.close()
            except Exception:
                pass

    # ------------------------------------------------------------
    # Assign membership type (only active users)
    # ------------------------------------------------------------
    def assign_type(self):
        if not self.selected_user_id:
            messagebox.showwarning("Select Member", "Please select a member first.")
            return
        if self.selected_user_is_active != 1:
            messagebox.showwarning("Inactive Member", "Only active members can change membership type.")
            return

        chosen_name = self.type_combo.get()
        if not chosen_name:
            messagebox.showwarning("Select Type", "Please select a membership type.")
            return

        new_type_id = self.membership_types.get(chosen_name)
        if not new_type_id:
            messagebox.showerror("Type Error", "Selected membership type not found.")
            return

        # If same as current, do nothing
        current = self.get_current_membership_type(self.selected_user_id)
        if current == chosen_name:
            messagebox.showinfo("No Change", "Selected type is already the current type.")
            return

        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Database connection failed.")
            return

        try:
            cur = conn.cursor()

            # close current membership (if any)
            cur.execute("""
                UPDATE UserMemberships
                SET EndDate = CAST(GETDATE() AS DATE)
                WHERE UserID = ? AND EndDate IS NULL
            """, (self.selected_user_id,))

            # insert new membership
            cur.execute("""
                INSERT INTO UserMemberships (UserID, MembershipTypeID, StartDate, EndDate)
                VALUES (?, ?, CAST(GETDATE() AS DATE), NULL)
            """, (self.selected_user_id, new_type_id))

            conn.commit()

            # refresh current type + preview
            self.lbl_current_type.config(text=chosen_name)
            self.lbl_assigned_type.config(text="—")
            self.type_combo.set("")

            messagebox.showinfo("Success", "Membership type updated.")

        except Exception as e:
            try:
                conn.rollback()
            except Exception:
                pass
            messagebox.showerror("DB Error", str(e))
        finally:
            try:
                conn.close()
            except Exception:
                pass