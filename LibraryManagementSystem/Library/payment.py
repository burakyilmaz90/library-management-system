import tkinter as tk
from tkinter import ttk, messagebox
import os
from PIL import Image, ImageTk
from Library.database import get_connection


class PaymentManagementPage(tk.Frame):
    def __init__(self, master, user_id):
        super().__init__(master, width=800, height=600)
        self.master = master
        self.user_id = user_id
        self.pack_propagate(False)

        self.selected_fine = None  # (fine_id, amount)

        # ================= BACKGROUND =================
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "paymentmanagement.png")
        bg = Image.open(bg_path).resize((800, 600))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0, relwidth=1, relheight=1)

        # ================= BACK BUTTON =================
        tk.Button(
            self,
            text="⟵ BACK",
            font=("Georgia", 10, "bold"),
            bg="#D9C7BD",
            fg="#3A2F2A",
            command=getattr(self.master, "go_back", self.master.destroy)
        ).place(x=20, y=20)

        # ================= TABLE =================
        self.build_table()

        # ================= FORM =================
        self.method_var = tk.StringVar()
        self.amount_var = tk.StringVar()

        # Payment Method
        self.method_combo = ttk.Combobox(
            self,
            textvariable=self.method_var,
            state="readonly"
        )
        self.method_combo.place(x=170, y=455, width=220, height=28)
        self.method_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_button())

        # Amount (readonly)
        tk.Entry(
            self,
            textvariable=self.amount_var,
            state="readonly"
        ).place(x=170, y=495, width=220, height=28)

        # Confirm Button
        self.confirm_btn = tk.Button(
            self,
            text="CONFIRM PAYMENT",
            font=("Georgia", 12, "bold"),
            bg="#d8d8d8",
            fg="#b58f7c",
            state="disabled",
            command=self.confirm_payment
        )
        self.confirm_btn.place(x=475, y=470, width=260, height=45)

        # ================= LOAD =================
        self.load_payment_methods()
        self.load_unpaid_fines()

    # =================================================
    # TABLE
    # =================================================
    def build_table(self):
        container = tk.Frame(self, bg="#f6c37a")
        container.place(x=80, y=125, width=640, height=240)
        columns = ("FineID", "Type", "CreatedDate", "Amount")
        self.tree = ttk.Treeview(container, columns=columns, show="headings", height=8)

        self.tree.heading("FineID", text="Fine")
        self.tree.heading("Type", text="Type")
        self.tree.heading("CreatedDate", text="Created Date")
        self.tree.heading("Amount", text="Amount")

        self.tree.column("FineID", width=70, anchor="center")
        self.tree.column("Type", width=170)
        self.tree.column("CreatedDate", width=130, anchor="center")
        self.tree.column("Amount", width=90, anchor="e")

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.place(x=0, y=0, width=615, height=240)
        scrollbar.place(x=615, y=0, width=25, height=240)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    # =================================================
    # LOADERS
    # =================================================
    def load_payment_methods(self):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT MethodName FROM PaymentMethods ORDER BY MethodName")
            self.method_combo["values"] = [r[0] for r in cur.fetchall()]
        finally:
            conn.close()

    def load_unpaid_fines(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT
                    F.FineID,
                    F.FineType,
                    CONVERT(VARCHAR(10), F.CreatedDate, 120),
                    F.Amount
                FROM Fines F
                JOIN Loans L ON F.LoanID = L.LoanID
                WHERE L.UserID = ?
                  AND F.IsPaid = 0
                ORDER BY F.CreatedDate DESC
            """, (self.user_id,))

            for row in cur.fetchall():
                self.tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        f"{row[3]:.2f} ₺"
                    )
                )
        finally:
            conn.close()

        self.selected_fine = None
        self.amount_var.set("")
        self.refresh_button()

    # =================================================
    # EVENTS
    # =================================================
    def on_select(self, event=None):
        sel = self.tree.selection()
        if not sel:
            self.selected_fine = None
            self.amount_var.set("")
            self.refresh_button()
            return

        values = self.tree.item(sel[0], "values")
        self.selected_fine = (int(values[0]), float(values[3].replace(" ₺", "")))
        self.amount_var.set(values[3])
        self.refresh_button()

    def refresh_button(self):
        ok = self.selected_fine and self.method_var.get().strip()
        self.confirm_btn.config(state="normal" if ok else "disabled")

    # =================================================
    # PAYMENT
    # =================================================
    def confirm_payment(self):
        fine_id, amount = self.selected_fine
        method_name = self.method_var.get()

        conn = get_connection()
        try:
            cur = conn.cursor()

            # Method ID
            cur.execute("""
                SELECT PaymentMethodID
                FROM PaymentMethods
                WHERE MethodName = ?
            """, (method_name,))
            method_id = cur.fetchone()[0]

            # Insert payment
            cur.execute("""
                INSERT INTO Payments (FineID, PaymentMethodID, Amount, PaymentDate)
                VALUES (?, ?, ?, GETDATE())
            """, (fine_id, method_id, amount))

            # Update fine
            cur.execute("""
                UPDATE Fines
                SET IsPaid = 1
                WHERE FineID = ?
            """, (fine_id,))

            conn.commit()

            messagebox.showinfo(
                "Success",
                f"Payment completed successfully.\n\nFine ID: {fine_id}\nAmount: {amount:.2f} ₺"
            )

            self.load_unpaid_fines()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", str(e))
        finally:
            conn.close()
