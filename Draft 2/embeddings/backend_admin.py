import customtkinter as ctk
from tkinter import messagebox
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base
import bcrypt

# ----------------------------
# DATABASE SETUP
# ----------------------------
Base = declarative_base()
engine = create_engine('sqlite:///attendence.db', echo=False)
Session = sessionmaker(bind=engine)
session = Session()


# ----------------------------
# STUDENT MODEL
# ----------------------------
class Student(Base):
    __tablename__ = 'students'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    student_id = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    embedding_path = Column(String, nullable=True)


Base.metadata.create_all(engine)


# ----------------------------
# HELPER FUNCTIONS
# ----------------------------
def hash_password(password):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def get_all_students():
    return session.query(Student).all()


def add_student(name, student_id, password, embedding_path=None):
    try:
        hashed = hash_password(password)
        new_stud = Student(
            name=name,
            student_id=student_id,
            password=hashed,
            embedding_path=embedding_path
        )
        session.add(new_stud)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        messagebox.showerror("Error", f"Could not add student:\n{e}")
        return False


def update_student(student_id, new_name=None, new_password=None):
    try:
        stud = session.query(Student).filter_by(student_id=student_id).first()
        if not stud:
            messagebox.showerror("Error", "Student not found!")
            return
        if new_name:
            stud.name = new_name
        if new_password:
            stud.password = hash_password(new_password)
        session.commit()
        messagebox.showinfo("Success", "Student updated successfully!")
    except Exception as e:
        session.rollback()
        messagebox.showerror("Error", str(e))


def delete_student(student_id):
    try:
        stud = session.query(Student).filter_by(student_id=student_id).first()
        if not stud:
            messagebox.showerror("Error", "Student not found!")
            return
        session.delete(stud)
        session.commit()
        messagebox.showinfo("Success", f"Deleted {stud.name}")
    except Exception as e:
        session.rollback()
        messagebox.showerror("Error", str(e))


# ----------------------------
# UI SETUP
# ----------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("Admin Dashboard — Attendance System")
root.geometry("1000x600")

# Colors
GOLD = "#FFD700"
BG = "#1E1E1E"
root.configure(fg_color=BG)

# ----------------------------
# LEFT PANEL — Student List
# ----------------------------
frame_left = ctk.CTkFrame(root, width=400, fg_color="#2B2B2B", corner_radius=15)
frame_left.pack(side="left", fill="y", padx=20, pady=20)

label_title = ctk.CTkLabel(frame_left, text="🧑 STUDENT DATABASE",
                           text_color=GOLD, font=("Arial Bold", 20))
label_title.pack(pady=10)

student_listbox = ctk.CTkTextbox(frame_left, width=350, height=400,
                                 fg_color="#1E1E1E", text_color="white")
student_listbox.pack(pady=10)


def refresh_students():
    student_listbox.delete("1.0", "end")
    all_students = get_all_students()
    if not all_students:
        student_listbox.insert("end", "No students found.\n")
        return
    for s in all_students:
        student_listbox.insert("end", f"Name: {s.name}\nID: {s.student_id}\n\n")


refresh_btn = ctk.CTkButton(frame_left, text="🔄 Refresh", fg_color=GOLD,
                            hover_color="#E5C100", text_color="black",
                            command=refresh_students)
refresh_btn.pack(pady=10)

# ----------------------------
# RIGHT PANEL — Controls
# ----------------------------
frame_right = ctk.CTkFrame(root, fg_color="#2B2B2B", corner_radius=15)
frame_right.pack(side="right", expand=True, fill="both", padx=20, pady=20)

ctk.CTkLabel(frame_right, text="Add / Update / Delete Student",
             text_color=GOLD, font=("Arial Bold", 18)).pack(pady=10)

# Inputs
entry_name = ctk.CTkEntry(frame_right, placeholder_text="Name")
entry_name.pack(pady=5)
entry_id = ctk.CTkEntry(frame_right, placeholder_text="Student ID")
entry_id.pack(pady=5)
entry_password = ctk.CTkEntry(frame_right, placeholder_text="Password", show="*")
entry_password.pack(pady=5)


def handle_add():
    n = entry_name.get().strip()
    sid = entry_id.get().strip()
    pw = entry_password.get().strip()
    if not (n and sid and pw):
        messagebox.showerror("Error", "Please fill all fields!")
        return
    if add_student(n, sid, pw):
        messagebox.showinfo("Success", f"Added {n}")
        refresh_students()


def handle_update():
    sid = entry_id.get().strip()
    n = entry_name.get().strip()
    pw = entry_password.get().strip()
    if not sid:
        messagebox.showerror("Error", "Enter the student ID to update!")
        return
    update_student(sid, n, pw)
    refresh_students()


def handle_delete():
    sid = entry_id.get().strip()
    if not sid:
        messagebox.showerror("Error", "Enter the student ID to delete!")
        return
    delete_student(sid)
    refresh_students()


btn_add = ctk.CTkButton(frame_right, text="➕ Add Student",
                        fg_color=GOLD, hover_color="#E5C100", text_color="black",
                        command=handle_add)
btn_add.pack(pady=8)

btn_update = ctk.CTkButton(frame_right, text="✏️ Update Student",
                           fg_color="#FFD700", hover_color="#E5C100",
                           text_color="black", command=handle_update)
btn_update.pack(pady=8)

btn_delete = ctk.CTkButton(frame_right, text="🗑️ Delete Student",
                           fg_color="#FF4D4D", hover_color="#CC0000",
                           command=handle_delete)
btn_delete.pack(pady=8)

root.mainloop()
