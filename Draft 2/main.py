import cv2
import face_recognition
import pickle
from database import Student, Attendance, session
import datetime
import numpy as np
import os
import sys
import time
import winsound
import serial  # <-- Arduino Communication

# -----------------------------
# Camera Initialization
# -----------------------------
def open_camera():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    if not cap.isOpened():
        print("⚠️ Camera not detected at index 0, trying index 1...")
        cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("❌ Could not open any camera!")
        sys.exit(1)

    return cap

# -----------------------------
# Connect to Arduino
# -----------------------------
try:
    arduino = serial.Serial('COM6', 9600, timeout=1)  # Change COM port if needed
    time.sleep(2)
    print("🔌 Arduino connected successfully.")
except Exception as e:
    print(f"⚠️ Could not connect to Arduino: {e}")
    arduino = None

# -----------------------------
# Load Encodings
# -----------------------------
print("📂 Loading student embeddings...")

students = session.query(Student).all()
known_encodings, known_student_refs = [], []

for student in students:
    if not os.path.exists(student.embedding_path):
        print(f"⚠️ Missing embedding for {student.name}")
        continue

    try:
        with open(student.embedding_path, 'rb') as f:
            enc = pickle.load(f)
            if isinstance(enc, list):
                known_encodings.extend(enc)
                known_student_refs.extend([student] * len(enc))
            else:
                known_encodings.append(enc)
                known_student_refs.append(student)
    except:
        print(f"❌ Error loading embedding for {student.name}")

print(f"✅ Loaded {len(known_student_refs)} registered face entries.")

# -----------------------------
# Attendance Logic
# -----------------------------
COOLDOWN_TIME = 5
last_marked = {}
recently_present = set()
reset_time = time.time() + COOLDOWN_TIME
last_sent_count = -1

def mark_attendance(student):
    today = datetime.date.today()
    record = Attendance(student_id=student.student_id, date=today)
    session.add(record)
    session.commit()
    last_marked[student.student_id] = time.time()
    recently_present.add(student.student_id)

# -----------------------------
# Color Values
# -----------------------------
GOLD = (0, 215, 255)
RED = (0, 0, 255)
WHITE = (255, 255, 255)

def get_attendance_rating(days_present):
    if days_present >= 20:
        return "🌟 Excellent", (0, 255, 0)
    elif days_present >= 10:
        return "👍 Good", (0, 215, 255)
    else:
        return "⚠️ Needs Improvement", (0, 0, 255)

# -----------------------------
# MAIN LOOP
# -----------------------------
cap = open_camera()
print("\n🎥 System Running — Press Q to quit.\n")

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    if time.time() > reset_time:
        recently_present.clear()
        reset_time = time.time() + COOLDOWN_TIME

    frame = cv2.resize(frame, (1280, 720))
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb)
    face_encodings = face_recognition.face_encodings(rgb, face_locations)

    recognized = False
    person_name = "Unknown"
    person_id = None
    attendance_days = 0
    rating_text, rating_color = "", WHITE
    status_message = ""

    for encoding, (top, right, bottom, left) in zip(face_encodings, face_locations):

        matches = face_recognition.compare_faces(known_encodings, encoding, tolerance=0.5)
        color = RED

        if True in matches:
            idx = matches.index(True)
            student = known_student_refs[idx]

            recognized = True
            person_name = student.name
            person_id = student.student_id
            color = GOLD

            attendance_days = session.query(Attendance).filter_by(student_id=person_id).count()
            rating_text, rating_color = get_attendance_rating(attendance_days)

            now = time.time()
            if person_id in last_marked and now - last_marked[person_id] < COOLDOWN_TIME:
                remaining = COOLDOWN_TIME - (now - last_marked[person_id])
                status_message = f"⏳ Already marked! Wait {int(remaining)}s"
            else:
                mark_attendance(student)
                winsound.Beep(1200, 150)
                status_message = "✅ Attendance Marked!"

                # ------ DOOR UNLOCK ------
                if arduino:
                    try:
                        arduino.write(b"UNLOCK\n")
                        print("🔓 Door unlock command sent (Arduino will handle 3s pulse).")
                    except:
                        print("⚠️ Arduino unlock signal failed")

        else:
            winsound.Beep(700, 100)

        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

    # ---- Send Present Count to Arduino ----
    current_count = len(recently_present)
    if arduino and current_count != last_sent_count:
        try:
            arduino.write(f"{current_count}\n".encode())
            last_sent_count = current_count
        except:
            print("⚠️ Failed to send count")

    # ---- UI Panel ----
    overlay = frame.copy()
    h, w, _ = frame.shape
    panel_w = int(w * 0.35)
    cv2.rectangle(overlay, (w - panel_w, 0), (w, h), (25, 25, 25), -1)
    frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)

    cv2.putText(frame, "ADMIN DASHBOARD", (w - panel_w + 25, 50), cv2.FONT_HERSHEY_DUPLEX, 1, GOLD, 2)

    start_y = 150

    if recognized:
        cv2.putText(frame, f"Name: {person_name}", (w - panel_w + 25, start_y), cv2.FONT_HERSHEY_SIMPLEX, 0.8, GOLD, 2)
        cv2.putText(frame, f"ID: {person_id}", (w - panel_w + 25, start_y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 1)
        cv2.putText(frame, f"Days Present: {attendance_days}", (w - panel_w + 25, start_y + 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 1)
        cv2.putText(frame, f"Performance: {rating_text}", (w - panel_w + 25, start_y + 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, rating_color, 2)
        cv2.putText(frame, status_message, (w - panel_w + 25, start_y + 170), cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 2)
    else:
        cv2.putText(frame, "Status: ❌ Unknown Face", (w - panel_w + 25, start_y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, RED, 2)

    cv2.putText(frame, f"🧍 Present Count: {len(recently_present)}", (w - panel_w + 25, h - 50), cv2.FONT_HERSHEY_DUPLEX, 0.8, GOLD, 2)

    cv2.imshow("Attendance System — Admin Mode", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# -----------------------------
# Cleanup
# -----------------------------
cap.release()
cv2.destroyAllWindows()

if arduino:
    arduino.close()
    print("🔒 Arduino disconnected.")
