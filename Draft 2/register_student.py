import cv2
import face_recognition
import pickle
import os
from database import Student, session
import numpy as np

def register_student():
    # Step 1: Collect student info
    name = input("Enter student name: ").strip()
    student_id = input("Enter student ID: ").strip()

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # CAP_DSHOW avoids warning on Windows
    embeddings_list = []

    os.makedirs("embeddings", exist_ok=True)

    print("\nPress 'C' to capture a photo, 'Q' to quit.\n")

    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            print("⚠️ Failed to grab frame from camera.")
            continue

        # Ensure frame is 8-bit uint
        if frame.dtype != np.uint8:
            frame = frame.astype(np.uint8)

        # Convert BGR → RGB safely
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Detect faces
        face_locations = face_recognition.face_locations(rgb_frame)

        # Display the video feed
        display_frame = frame.copy()
        for (top, right, bottom, left) in face_locations:
            cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 0), 2)

        cv2.imshow("Register Student (Press C to capture, Q to quit)", display_frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('c'):
            if len(face_locations) == 1:
                try:
                    face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
                    embeddings_list.append(face_encoding)
                    print(f"✅ Captured image {len(embeddings_list)}")
                except Exception as e:
                    print(f"❌ Error encoding face: {e}")
            elif len(face_locations) == 0:
                print("❗ No face detected — please make sure your face is clearly visible.")
            else:
                print("❗ Multiple faces detected — please ensure only one face is in the frame.")

        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    if not embeddings_list:
        print("❌ No embeddings captured. Registration aborted.")
        return

    # Save embeddings as pickle file
    file_path = os.path.join("embeddings", f"{student_id}.pkl")
    try:
        with open(file_path, 'wb') as f:
            pickle.dump(embeddings_list, f)
        print(f"💾 Saved embeddings to {file_path}")
    except Exception as e:
        print(f"❌ Failed to save embeddings: {e}")
        return

    # Add student record to database
    try:
        student = Student(name=name, student_id=student_id, embedding_path=file_path)
        session.add(student)
        session.commit()
        print(f"\n🎉 Student '{name}' registered successfully with {len(embeddings_list)} images!\n")
    except Exception as e:
        session.rollback()
        print(f"❌ Database error: {e}")

if __name__ == "__main__":
    register_student()
