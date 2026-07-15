import tkinter as tk
from loginadmin import AdminLoginPage
from admin import AdminDashboard
from membership import MembershipPolicyPage
from Library.database import get_connection
from addnewstaff import AddNewStaffWindow
from overview import AdminOverviewPage
from memberclassification import MemberClassificationPage
from fines import FinesPaymentsPage


class AdminApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.current_user_id = None
        self.current_fullname = "ADMIN"

        self.title("Admin Panel")
        self.geometry("900x500")
        self.resizable(False, False)

        self.current_frame = None
        self.history = []

        self.show_login()


    # ===============================
    # FRAME HANDLER
    # ===============================
    def show_frame(self, frame_class, *args):
        if self.current_frame:
            prev_args = getattr(self.current_frame, "_nav_args", ())
            self.history.append((self.current_frame.__class__, prev_args))
            self.current_frame.destroy()

        self.current_frame = frame_class(self, *args)
        self.current_frame._nav_args = args
        self.current_frame.pack(fill="both", expand=True)

    # ===============================
    # LOGIN
    # ===============================
    def show_fines_payments(self, user_id=None, fullname=None):
        if user_id is not None:
            self.current_user_id = user_id
        if fullname is not None:
            self.current_fullname = fullname

        self.show_frame(
            FinesPaymentsPage,
            self.current_user_id,
            self.current_fullname
        )

    def show_login(self):
        self.clear()
        self.current_frame = AdminLoginPage(self)
        self.current_frame.pack(fill="both", expand=True)

    # ===============================
    # ADMIN DASHBOARD
    # ===============================
    def show_admin_dashboard(self, user_id=None, fullname=None):
        if user_id is not None:
            self.current_user_id = user_id
        if fullname is not None:
            self.current_fullname = fullname

        self.show_frame(
            AdminDashboard,
            self.current_user_id,
            self.current_fullname
        )

    # ===============================
    # MEMBERSHIP POLICY
    # ===============================
    def show_membership_policy(self):
        self.show_frame(MembershipPolicyPage)

    def show_add_new_staff(self, user_id=None):
        # history’ye yazsın diye show_frame kullanıyoruz
        self.show_frame(AddNewStaffWindow)

    def show_admin_overview(self):
        self.show_frame(AdminOverviewPage)

    def show_staff_activation(self):
        from staffactivation import StaffActivationPage
        self.show_frame(StaffActivationPage)

    def show_member_classification(self):
        from memberclassification import MemberClassificationPage
        self.show_frame(MemberClassificationPage)

    # ===============================
    # BACK
    # ===============================
    def go_back(self):
        if not self.history:
            return
        frame_class, args = self.history.pop()
        self.show_frame(frame_class, *args)

    def clear(self):
        if self.current_frame:
            self.current_frame.destroy()
            self.current_frame = None

    def clear_frame(self):
        for w in self.winfo_children():
            w.destroy()


if __name__ == "__main__":
    app = AdminApp()
    app.mainloop()
