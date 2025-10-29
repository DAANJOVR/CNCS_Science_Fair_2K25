import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from database import Student, Attendance, session
import winsound
import matplotlib.pyplot as plt

# --- LOGIN CREDENTIALS ---
ADMIN_USERNAME = "cncs"
ADMIN_PASSWORD = "ambadikuttan"


class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Dashboard - Golden Mode")
        self.root.geometry("1000x620")
        self.root.configure(bg="#141414")

        # --- STYLE ---
        style = ttk.Style(self.root)
        style.theme_use("default")

        style.configure("Treeview",
                        background="#1f1f1f",
                        foreground="white",
                        fieldbackground="#1f1f1f",
                        rowheight=28,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                        background="#b8860b",
                        foreground="black",
                        font=("Segoe UI Semibold", 11))
        style.map("Treeview", background=[("selected", "#b8860b")])

        style.configure("Golden.TButton",
                        background="#b8860b",
                        foreground="black",
                        font=("Segoe UI Semibold", 12),
                        borderwidth=0,
                        padding=10)
        style.map("Golden.TButton", background=[("active", "#d4af37")])

        # --- TITLE ---
        title_frame = tk.Frame(root, bg="#141414")
        title_frame.pack(fill="x", pady=15)

        title = tk.Label(title_frame, text="📊 ADMIN DASHBOARD",
                         font=("Segoe UI Black", 26, "bold"),
                         bg="#141414", fg="#FFD700", anchor="center")
        title.pack(expand=True)

        # --- STUDENT LIST ---
        self.tree = ttk.Treeview(root, columns=("ID", "Name"), show='headings', style="Treeview")
        self.tree.heading("ID", text="Student ID")
        self.tree.heading("Name", text="Name")
        self.tree.column("ID", width=180, anchor="center")
        self.tree.column("Name", width=350, anchor="center")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=25, pady=15)

        # --- BUTTONS ---
        btn_frame = tk.Frame(root, bg="#141414")
        btn_frame.pack(pady=15)

        ttk.Button(btn_frame, text="View Attendance", command=self.view_attendance, style="Golden.TButton").pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Refresh", command=self.load_students, style="Golden.TButton").pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Attendance Summary", command=self.view_summary, style="Golden.TButton").pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="📈 View Graph", command=self.show_graph, style="Golden.TButton").pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="✏️ Edit Student", command=self.edit_student, style="Golden.TButton").pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="🗑️ Delete Student", command=self.delete_student, style="Golden.TButton").pack(side=tk.LEFT, padx=10)

        self.load_students()

    # -------------------
    # Load Student Data
    # -------------------
    def load_students(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        students = session.query(Student).all()
        if not students:
            self.tree.insert("", "end", values=("—", "No students found"))
            return
        for s in students:
            self.tree.insert("", "end", values=(s.student_id, s.name))

    # -------------------
    # View Individual Attendance
    # -------------------
    def view_attendance(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showinfo("Info", "Please select a student.")
            return
        student_id = self.tree.item(selected)['values'][0]
        student = session.query(Student).filter_by(student_id=student_id).first()
        if not student:
            messagebox.showerror("Error", "Student not found in database.")
            return
        records = session.query(Attendance).filter_by(student_id=student_id).order_by(Attendance.date).all()

        top = tk.Toplevel(self.root)
        top.title(f"Attendance - {student.name}")
        top.geometry("500x450")
        top.configure(bg="#141414")

        tk.Label(top, text=f"📅 Attendance for {student.name}",
                 bg="#141414", fg="#FFD700",
                 font=("Segoe UI Semibold", 15)).pack(pady=10)

        style = ttk.Style(top)
        style.configure("Golden.Treeview",
                        background="#1f1f1f",
                        foreground="white",
                        fieldbackground="#1f1f1f",
                        rowheight=25)
        style.configure("Golden.Treeview.Heading",
                        background="#b8860b",
                        foreground="black")

        tree = ttk.Treeview(top, columns=("Date", "Status"), show='headings', style="Golden.Treeview")
        tree.heading("Date", text="Date")
        tree.heading("Status", text="Status")
        tree.column("Date", width=200, anchor="center")
        tree.column("Status", width=120, anchor="center")
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        if not records:
            tree.insert("", "end", values=("—", "No Records"))
            return

        for r in records:
            tree.insert("", "end", values=(r.date, getattr(r, 'status', 'Present')))

    # -------------------
    # Attendance Summary
    # -------------------
    def view_summary(self):
        top = tk.Toplevel(self.root)
        top.title("Attendance Summary")
        top.geometry("600x450")
        top.configure(bg="#141414")

        tk.Label(top, text="📘 Attendance Summary",
                 bg="#141414", fg="#FFD700",
                 font=("Segoe UI Semibold", 15)).pack(pady=10)

        style = ttk.Style(top)
        style.configure("Golden.Treeview",
                        background="#1f1f1f",
                        foreground="white",
                        fieldbackground="#1f1f1f",
                        rowheight=25)
        style.configure("Golden.Treeview.Heading",
                        background="#b8860b",
                        foreground="black")

        tree = ttk.Treeview(top, columns=("ID", "Name", "Days Present"), show='headings', style="Golden.Treeview")
        tree.heading("ID", text="Student ID")
        tree.heading("Name", text="Name")
        tree.heading("Days Present", text="Days Present")
        tree.column("ID", width=150, anchor="center")
        tree.column("Name", width=250, anchor="center")
        tree.column("Days Present", width=150, anchor="center")
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        students = session.query(Student).all()
        if not students:
            tree.insert("", "end", values=("—", "No Data", "—"))
            return

        for s in students:
            count = session.query(Attendance).filter_by(student_id=s.student_id).count()
            tree.insert("", "end", values=(s.student_id, s.name, count))

    # -------------------
    # Show Attendance Graph
    # -------------------
    def show_graph(self):
        students = session.query(Student).all()
        names = [s.name for s in students]
        counts = [session.query(Attendance).filter_by(student_id=s.student_id).count() for s in students]

        if not names:
            winsound.Beep(700, 300)
            messagebox.showinfo("Info", "No attendance data to display.")
            return

        plt.figure(figsize=(8, 5))
        plt.bar(names, counts, color="#FFD700")
        plt.title("📈 Attendance Overview", fontsize=16, fontweight="bold")
        plt.xlabel("Students", fontsize=12)
        plt.ylabel("Days Present", fontsize=12)
        plt.xticks(rotation=30, ha="right")
        plt.grid(axis='y', linestyle='--', alpha=0.6)
        plt.tight_layout()
        plt.show()

    # -------------------
    # Edit Student
    # -------------------
    def edit_student(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showinfo("Info", "Please select a student to edit.")
            return

        student_id = self.tree.item(selected)['values'][0]
        student = session.query(Student).filter_by(student_id=student_id).first()
        if not student:
            messagebox.showerror("Error", "Student not found.")
            return

        new_name = simpledialog.askstring("Edit Name", f"Enter new name for {student.name}:", initialvalue=student.name)
        new_id = simpledialog.askstring("Edit ID", "Enter new student ID:", initialvalue=student.student_id)

        if new_name and new_id:
            try:
                student.name = new_name.strip()
                student.student_id = new_id.strip()
                session.commit()
                messagebox.showinfo("Success", "✅ Student details updated successfully!")
                self.load_students()
            except Exception as e:
                session.rollback()
                messagebox.showerror("Error", f"Failed to update: {e}")

    # -------------------
    # Delete Student
    # -------------------
    def delete_student(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showinfo("Info", "Please select a student to delete.")
            return

        student_id = self.tree.item(selected)['values'][0]
        student = session.query(Student).filter_by(student_id=student_id).first()

        if not student:
            messagebox.showerror("Error", "Student not found.")
            return

        confirm = messagebox.askyesno("Confirm Deletion", f"Are you sure you want to delete {student.name}? This will remove all related attendance records.")
        if confirm:
            try:
                # Delete related attendance records
                session.query(Attendance).filter_by(student_id=student_id).delete()
                session.delete(student)
                session.commit()
                messagebox.showinfo("Deleted", f"🗑️ {student.name} has been deleted.")
                self.load_students()
            except Exception as e:
                session.rollback()
                messagebox.showerror("Error", f"Could not delete: {e}")


# -------------------
# Login Window
# -------------------
def login_window():
    login = tk.Tk()
    login.title("Admin Login")
    login.geometry("450x360")
    login.configure(bg="#141414")

    tk.Label(login, text="🔐 Admin Login",
             font=("Segoe UI Semibold", 20),
             bg="#141414", fg="#FFD700").pack(pady=25)

    tk.Label(login, text="Username", bg="#141414", fg="white", font=("Segoe UI", 11)).pack(pady=2)
    username_entry = tk.Entry(login, font=("Segoe UI", 12), justify="center", width=30, bg="#1f1f1f", fg="white", insertbackground="white")
    username_entry.pack(pady=5)

    tk.Label(login, text="Password", bg="#141414", fg="white", font=("Segoe UI", 11)).pack(pady=2)
    password_entry = tk.Entry(login, show="*", font=("Segoe UI", 12), justify="center", width=30, bg="#1f1f1f", fg="white", insertbackground="white")
    password_entry.pack(pady=5)

    feedback = tk.Label(login, text="", bg="#141414", fg="red", font=("Segoe UI", 9))
    feedback.pack(pady=4)

    def check_login():
        username = username_entry.get().strip()
        password = password_entry.get().strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            winsound.Beep(900, 180)
            winsound.Beep(1200, 180)
            winsound.Beep(1500, 220)
            login.destroy()
            root = tk.Tk()
            AdminDashboard(root)
            root.mainloop()
        else:
            feedback.config(text="❌ Invalid username or password!")

    style = ttk.Style(login)
    style.configure("GoldenLogin.TButton",
                    background="#b8860b",
                    foreground="black",
                    font=("Segoe UI Semibold", 13),
                    padding=10)
    style.map("GoldenLogin.TButton", background=[("active", "#d4af37")])

    ttk.Button(login, text="Login", command=check_login, style="GoldenLogin.TButton").pack(pady=25)

    login.mainloop()


if __name__ == "__main__":
    login_window()
