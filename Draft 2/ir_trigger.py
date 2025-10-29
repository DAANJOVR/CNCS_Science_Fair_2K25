import serial
import subprocess
import time
import psutil  # install with: pip install psutil
import threading

PORT = "COM5"  # Change this to your Arduino COM port
BAUD = 9600
SECRET_EXIT_CODE = "exit123"  # the only way to stop the program

def is_main_running():
    """Check if main.py is already running."""
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['cmdline'] and "main.py" in proc.info['cmdline']:
                return True
        except Exception:
            continue
    return False

def run_main():
    """Start main.py if not already running."""
    if not is_main_running():
        print("🚀 Launching main.py...")
        subprocess.Popen(["python", "main.py"])
    else:
        print("⚙️ main.py already running — no need to start again.")

def serial_listener():
    """Continuously listen for IR sensor detection from Arduino."""
    try:
        ser = serial.Serial(PORT, BAUD, timeout=1)
        print(f"🔌 Listening on {PORT} for IR detection...")

        while True:
            line = ser.readline().decode().strip()
            if line == "DETECT":
                print("👀 Person detected!")
                run_main()
                time.sleep(2)  # debounce delay

    except Exception as e:
        print(f"⚠️ Serial error: {e}")
        time.sleep(5)
        serial_listener()  # auto-restart listener if connection drops

def secret_exit_listener():
    """Hidden command to exit the script."""
    while True:
        cmd = input("")
        if cmd.strip() == SECRET_EXIT_CODE:
            print("🔒 Secret exit command accepted. Shutting down...")
            exit(0)
        else:
            print("❌ Invalid command.")

if __name__ == "__main__":
    print("🧠 Smart Attendance Watchdog Running Forever")
    print(f"Type '{SECRET_EXIT_CODE}' to stop the system.\n")

    threading.Thread(target=secret_exit_listener, daemon=True).start()
    serial_listener()
