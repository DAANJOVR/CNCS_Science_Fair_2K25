import tkinter as tk
import subprocess
import serial
import threading
import time

# -------- SETTINGS --------
ARDUINO_PORT = "COM6"   # Change if needed
BAUD_RATE = 9600

MAIN_SCRIPT = "main.py"
ADMIN_SCRIPT = "admin_dashboard.py"
REGISTER_SCRIPT = "register_student.py"
ADMIN_PASSWORD = "admin123"   # Change this

global_ser = None


# -------- INITIALIZE SERIAL CONNECTION --------
def init_serial():
    global global_ser
    while True:
        try:
            global_ser = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
            print("✅ Arduino Connected")
            break
        except:
            print("⏳ Waiting for Arduino...")
            time.sleep(2)


# -------- IR SENSOR BACKGROUND WATCHING --------
def watch_ir_sensor():
    init_serial()
    while True:
        try:
            line = global_ser.readline().decode().strip()
            if line == "DETECTED":      # Arduino sends this when IR triggers
                print("🔔 IR Trigger → Launching Attendance System")
                subprocess.Popen(["python", MAIN_SCRIPT])
                time.sleep(5)  # Prevent rapid auto-relaunch
        except:
            pass


# Start IR sensor listener thread
threading.Thread(target=watch_ir_sensor, daemon=True).start()


# -------- UI --------
root = tk.Tk()
root.title("School Attendance Control Panel")
root.geometry("650x400")
root.configure(bg="#2B2B2B")

# Golden theme button style
button_style = {
    "bg": "#C89D29",
    "fg": "black",
    "activebackground": "#E6BE5A",
    "activeforeground": "black",
    "font": ("Segoe UI", 14, "bold"),
    "relief": "flat",
    "bd": 0,
    "width": 22,
    "height": 2
}

title_label = tk.Label(root, text="ADMIN CONTROL PANEL", fg="#C89D29", bg="#2B2B2B",
                       font=("Segoe UI", 28, "bold"))
title_label.pack(pady=30)


# -------- BUTTON ACTIONS --------
def run_main():
    subprocess.Popen(["python", MAIN_SCRIPT])

def run_admin():
    subprocess.Popen(["python", ADMIN_SCRIPT])

def run_register():
    subprocess.Popen(["python", REGISTER_SCRIPT])

def on_closing():
    top = tk.Toplevel(root)
    top.title("Enter Password")
    top.geometry("300x150")
    top.configure(bg="#2B2B2B")

    tk.Label(top, text="Enter Admin Password:", fg="white", bg="#2B2B2B", font=("Segoe UI", 12)).pack(pady=10)
    entry = tk.Entry(top, show="*", font=("Segoe UI", 12))
    entry.pack(pady=5)

    def check():
        if entry.get() == ADMIN_PASSWORD:
            root.destroy()
        else:
            entry.delete(0, tk.END)

    tk.Button(top, text="Confirm", **button_style, command=check).pack(pady=10)


# -------- BUTTONS --------
tk.Button(root, text="Start Attendance System", command=run_main, **button_style).pack(pady=10)
tk.Button(root, text="Open Admin Dashboard", command=run_admin, **button_style).pack(pady=10)
tk.Button(root, text="Register New Student", command=run_register, **button_style).pack(pady=10)

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()
