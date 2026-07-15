import tkinter as tk
from login import LoginFrame
from memberpage import MemberDashboard
from staffpage import StaffDashboard
from edit_profile import EditProfileWindow
from search_book import SearchBookWindow
from reservation import ReservationWindow
from loans import LoansWindow
from role_selection import RoleSelectionFrame
from database import get_connection
from staffmemberpage import StaffMemberPage
from reservationmanagement import ReservationManagement
from newbookregistration import NewBookRegistration
from staff_loan import LoanExtensionManagement
from staffloanreturn import LoanManagementPage
from payment import PaymentManagementPage


class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Library System")
        self.geometry("900x500")
        self.resizable(False, False)

        # Navigation history stack
        self.history = []

        # Selected role (Member/Staff/Admin)
        self.selected_role = None

        self.current_frame = None

        # Store dashboard info for quick return
        self.current_dashboard = None  # Stores (DashboardClass, user_id)

        # First screen → Role selection
        self.show_role_selection()

    # =====================================================
    # GENERAL FRAME LOADER
    # =====================================================
    def show_frame(self, frame_class, *args, push_history=True):
        if self.current_frame:
            if push_history:
                prev_args = getattr(self.current_frame, "_nav_args", ())
                self.history.append((self.current_frame.__class__, prev_args))
            self.current_frame.destroy()

        self.current_frame = frame_class(self, *args)
        self.current_frame._nav_args = args
        self.current_frame.pack(fill="both", expand=True)

    # =====================================================
    # GO BACK BUTTON HANDLER (FIXED)
    # =====================================================
    def go_back(self):
        from login import LoginFrame

        # Eğer Login ekranındaysak, Role Selection'a dön
        if isinstance(self.current_frame, LoginFrame):
            self.show_role_selection()
            return

        # Eğer history boşsa ve dashboard varsa, dashboard'a dön
        if not self.history:
            if self.current_dashboard:
                dashboard_class, user_id = self.current_dashboard
                if dashboard_class == MemberDashboard:
                    self.show_member_dashboard(user_id)
                elif dashboard_class == StaffDashboard:
                    self.show_staff_dashboard(user_id)
            return

        # History'den son sayfayı al
        last_frame, last_args = self.history.pop()

        # Dashboard'lara özel işlem
        if last_frame == MemberDashboard:
            self.show_member_dashboard(last_args[0] if last_args else None)
        elif last_frame == StaffDashboard:
            self.show_staff_dashboard(last_args[0] if last_args else None)
        else:
            # Normal sayfalar için
            self.show_frame(last_frame, *last_args, push_history=False)

    # =====================================================
    # ROLE SELECTION SCREEN
    # =====================================================
    def show_role_selection(self):
        if self.current_frame:
            self.current_frame.destroy()

        self.selected_role = None
        self.history.clear()  # Geçmişi temizle
        self.current_dashboard = None
        self.current_frame = RoleSelectionFrame(self)
        self.current_frame.pack(fill="both", expand=True)

    # =====================================================
    # LOGIN SCREEN
    # =====================================================
    def show_login(self):
        if self.current_frame:
            self.current_frame.destroy()

        self.history.clear()  # Login'de geçmişi temizle
        self.current_frame = LoginFrame(self)
        self.current_frame.pack(fill="both", expand=True)

    # =====================================================
    # MEMBER DASHBOARD (FIXED)
    # =====================================================
    def show_member_dashboard(self, user_id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT FullName FROM Users WHERE UserID=?", (user_id,))
        row = cursor.fetchone()
        fullname = row[0] if row else "USER"

        if self.current_frame:
            self.current_frame.destroy()

        # Dashboard açıldığında geçmişi temizle
        self.history.clear()
        self.current_dashboard = (MemberDashboard, user_id)

        self.current_frame = MemberDashboard(self, user_id, fullname)
        self.current_frame.pack(fill="both", expand=True)

    # =====================================================
    # STAFF DASHBOARD (FIXED)
    # =====================================================
    def show_staff_dashboard(self, user_id):
        self.current_user_id = user_id

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT FullName FROM Users WHERE UserID=?", (user_id,))
        row = cursor.fetchone()
        fullname = row[0] if row else "STAFF"

        if self.current_frame:
            self.current_frame.destroy()

        # Dashboard açıldığında geçmişi temizle
        self.history.clear()
        self.current_dashboard = (StaffDashboard, user_id)

        self.current_frame = StaffDashboard(self, user_id, fullname)
        self.current_frame.pack(fill="both", expand=True)

    # =====================================================
    # ADMIN DASHBOARD (FIXED)
    # =====================================================
    def show_admin_dashboard(self, user_id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT FullName FROM Users WHERE UserID=?", (user_id,))
        row = cursor.fetchone()
        fullname = row[0] if row else "ADMIN"

        if self.current_frame:
            self.current_frame.destroy()

        # Dashboard açıldığında geçmişi temizle
        self.history.clear()

        from admin.admin import AdminDashboard
        self.current_frame = AdminDashboard(self, user_id, fullname)
        self.current_frame.pack(fill="both", expand=True)

    # =====================================================
    # STAFF MEMBER MANAGEMENT PAGE
    # =====================================================
    def show_staff_member_page(self):
        from staffmemberpage import StaffMemberPage
        self.show_frame(StaffMemberPage)

    def show_staff_reservations(self, staff_id):
        from reservationmanagement import ReservationManagement
        self.show_frame(ReservationManagement, staff_id)

    # =====================================================
    # CLEAR CURRENT FRAME
    # =====================================================
    def clear_frame(self):
        if self.current_frame:
            self.current_frame.destroy()
            self.current_frame = None

    # =====================================================
    # NEW BOOK REGISTRATION (STAFF / ADMIN)
    # =====================================================
    def show_new_book_registration(self):
        self.show_frame(NewBookRegistration)

    def show_damage_reports(self):
        from damagereport import DamageReportFrame
        self.show_frame(DamageReportFrame, self.current_user_id)

    def show_loan_extensions(self, staff_id):
        self.show_frame(LoanExtensionManagement, staff_id)

    # =====================================================
    # OTHER PAGES
    # =====================================================
    def show_edit_profile(self, user_id):
        EditProfileWindow(self, user_id)

    def show_search_book(self, user_id):
        self.show_frame(SearchBookWindow, user_id)

    def show_reservation(self, user_id):
        self.show_frame(ReservationWindow, user_id)

    def show_loans(self, user_id):
        self.show_frame(LoansWindow, user_id)

    def show_staff_activation(self):
        from admin.staffactivation import StaffActivationPage
        self.show_frame(StaffActivationPage)

    def show_membership_policy(self):
        from admin.membership import MembershipPolicyPage
        self.show_frame(MembershipPolicyPage)

    def show_member_loans(self, member_id):
        self.show_frame(LoanManagementPage, member_id, self.current_user_id)

    def show_search_payment(self, user_id):
        from payment import PaymentManagementPage  # sende hangi dosyaysa
        self.show_frame(PaymentManagementPage, user_id)


# =====================================================
# RUN APP
# =====================================================
if __name__ == "__main__":
    app = App()
    app.mainloop()