import os
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from Library.database import get_connection



class FinesPaymentsPage(tk.Frame):
    def __init__(self, master, user_id=None, fullname="ADMIN"):
        super().__init__(master)
        self.master = master
        self.user_id = user_id
        self.fullname = fullname


        # ================= BACKGROUND =================
        BASE_DIR = os.path.dirname(__file__)
        bg_path = os.path.join(BASE_DIR, "fines.png")

        bg = Image.open(bg_path)
        bg = bg.resize((900, 500))
        self.bg_img = ImageTk.PhotoImage(bg)
        tk.Label(self, image=self.bg_img).place(x=0, y=0)

        # ================= BACK BUTTON =================
        back_btn = tk.Button(
            self,
            text="⟵ BACK",
            font=("PT Serif", 12, "bold"),
            bg="#E6D8CC",
            relief="flat",
            command=self.master.go_back
        )
        back_btn.place(x=30, y=25, width=120, height=35)
        back_btn.lift()

        # ================= FILTERS =================
        self.status_combo = ttk.Combobox(
            self,
            values=["All", "Paid", "Unpaid"],
            state="readonly",
            width=15
        )
        self.status_combo.place(x=225, y=102)
        self.status_combo.current(0)

        self.type_combo = ttk.Combobox(
            self,
            values=["All", "Late", "Lost", "Damage"],
            state="readonly",
            width=15
        )
        self.type_combo.place(x=550, y=100)
        self.type_combo.current(0)

        tk.Button(
            self,
            text="APPLY",
            font=("PT Serif", 11, "bold"),
            bg="#E6D8CC",
            relief="flat",
            command=self.apply_filters
        ).place(x=780, y=128, width=120, height=35)

        # ================= FINES TABLE =================
        self.fines_table = ttk.Treeview(
            self,
            columns=("FineID", "LoanID", "Type", "Amount", "Paid"),
            show="headings",
            height=9
        )

        self.fines_table.heading("FineID", text="Fine ID")
        self.fines_table.heading("LoanID", text="Loan ID")
        self.fines_table.heading("Type", text="Type")
        self.fines_table.heading("Amount", text="Amount")
        self.fines_table.heading("Paid", text="Paid")

        self.fines_table.column("FineID", width=60, anchor="center")
        self.fines_table.column("LoanID", width=70, anchor="center")
        self.fines_table.column("Type", width=80, anchor="center")
        self.fines_table.column("Amount", width=80, anchor="center")
        self.fines_table.column("Paid", width=60, anchor="center")

        self.fines_table.place(x=100, y=170, width=360, height=215)

        # ================= PAYMENTS TABLE =================
        self.payments_table = ttk.Treeview(
            self,
            columns=("Date", "Amount", "Method"),
            show="headings",
            height=9
        )

        self.payments_table.heading("Date", text="Payment Date")
        self.payments_table.heading("Amount", text="Amount")
        self.payments_table.heading("Method", text="Method")

        self.payments_table.column("Date", width=130, anchor="center")
        self.payments_table.column("Amount", width=90, anchor="center")
        self.payments_table.column("Method", width=100, anchor="center")

        self.payments_table.place(x=500, y=170, width=360, height=215)

        # ================= SUMMARY =================
        self.total_unpaid_label = tk.Label(
            self,
            text="0.00",
            font=("PT Serif", 12, "bold"),
            bg="white"
        )
        self.total_unpaid_label.place(x=285, y=430, width=170, height=30)

        self.collected_today_label = tk.Label(
            self,
            text="0.00",
            font=("PT Serif", 12, "bold"),
            bg="white"
        )
        self.collected_today_label.place(x=665, y=430, width=170, height=30)

        # ============ INITIAL LOAD ============
        self.load_fines()  # filters = All/All => tüm fines
        self.load_payments()  # her zaman ödeme kayıtları
        self.load_summary()  # total unpaid + collected today



    def apply_filters(self):
        """APPLY butonu: sadece fines filtrelenir, payments sabit kalır."""
        self.load_fines()
        self.load_summary()

    def load_fines(self):
        """Sol tablo: Fines (All/Paid/Unpaid + Type filtresi)."""
        # tabloyu temizle
        for item in self.fines_table.get_children():
            self.fines_table.delete(item)

        status = self.status_combo.get() or "All"
        ftype = self.type_combo.get() or "All"

        sql = """
            SELECT
                f.FineID,
                f.LoanID,
                f.FineType,
                f.Amount,
                CASE WHEN f.IsPaid = 1 THEN 'Paid' ELSE 'Unpaid' END AS PaidText
            FROM Fines f
            WHERE 1=1
        """
        params = []

        # status filter
        if status == "Paid":
            sql += " AND f.IsPaid = 1"
        elif status == "Unpaid":
            sql += " AND f.IsPaid = 0"

        # type filter
        if ftype != "All":
            sql += " AND f.FineType = ?"
            params.append(ftype)

        sql += " ORDER BY f.CreatedDate DESC"

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute(sql, tuple(params))
            for row in cur.fetchall():
                # row already matches columns: FineID, LoanID, Type, Amount, Paid
                self.fines_table.insert("", "end", values=list(row))


        finally:
            try:
                conn.close()
            except Exception:
                pass

    def load_payments(self):
        """Sağ tablo: Payments (sadece alınan ödemeler). Filtre yok."""
        for item in self.payments_table.get_children():
            self.payments_table.delete(item)

        sql = """
            SELECT
                p.PaymentDate,
                p.Amount,
                pm.MethodName
            FROM Payments p
            JOIN PaymentMethods pm
                ON pm.PaymentMethodID = p.PaymentMethodID
            ORDER BY p.PaymentDate DESC
        """

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute(sql)
            for row in cur.fetchall():
                self.payments_table.insert("", "end", values=list(row))

        finally:
            try:
                conn.close()
            except Exception:
                pass

    def load_summary(self):
        """Alt kutular: Total Unpaid ve Collected Today."""
        # defaults
        self.total_unpaid_label.config(text="0.00")
        self.collected_today_label.config(text="0.00")

        conn = get_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()


            ftype = self.type_combo.get() or "All"
            sql_unpaid = "SELECT COALESCE(SUM(Amount),0) FROM Fines WHERE IsPaid = 0"
            params = []
            if ftype != "All":
                sql_unpaid += " AND FineType = ?"
                params.append(ftype)

            cur.execute(sql_unpaid, tuple(params))
            total_unpaid = cur.fetchone()[0] or 0


            sql_today = """
                SELECT COALESCE(SUM(p.Amount),0)
                FROM Payments p
                JOIN Fines f ON f.FineID = p.FineID
                WHERE CAST(p.PaymentDate AS DATE) = CAST(GETDATE() AS DATE)
            """
            params2 = []
            if ftype != "All":
                sql_today += " AND f.FineType = ?"
                params2.append(ftype)

            cur.execute(sql_today, tuple(params2))
            collected_today = cur.fetchone()[0] or 0


            self.total_unpaid_label.config(text=f"{total_unpaid:,.2f}")
            self.collected_today_label.config(text=f"{collected_today:,.2f}")

        finally:
            try:
                conn.close()
            except Exception:
                pass