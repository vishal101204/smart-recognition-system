import cv2
import torch
import numpy as np
import os
from datetime import datetime
import mysql.connector
from facenet_pytorch import MTCNN, InceptionResnetV1

print("Starting Smart Attendance System...")

# Device
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Load models
mtcnn = MTCNN(keep_all=True, device=device)
resnet = InceptionResnetV1(pretrained='vggface2').eval().to(device)

# MySQL connection
def mark_attendance(name):
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Vishal@123",
            database="attendance_system"
        )

        cursor = conn.cursor()

        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M:%S")

        # Check duplicate
        cursor.execute(
            "SELECT * FROM attendance WHERE name=%s AND date=%s",
            (name, date)
        )

        result = cursor.fetchone()

        if result is None:
            cursor.execute(
                "INSERT INTO attendance (name, date, time) VALUES (%s, %s, %s)",
                (name, date, time)
            )
            conn.commit()
            print(f"{name} marked present")
        else:
            print(f"{name} already marked today")

        conn.close()

    except Exception as e:
        print("DB Error:", e)


# Store known faces
known_embeddings = []
known_names = []

# Load known faces
def load_known_faces():
    folder = "known_faces"

    for file in os.listdir(folder):
        path = os.path.join(folder, file)

        img = cv2.imread(path)
        if img is None:
            print("Error reading:", file)
            continue

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        face = mtcnn(img_rgb)

        if face is None:
            print("Face not detected in:", file)
            continue

        if len(face.shape) == 4:
            face = face[0]

        if len(face.shape) == 3:
            face = face.unsqueeze(0)

        embedding = resnet(face.to(device)).detach().cpu().numpy()

        known_embeddings.append(embedding)
        known_names.append(os.path.splitext(file)[0])

    print("Known faces loaded:", known_names)


load_known_faces()

# Start camera
cap = cv2.VideoCapture(0)

print("Camera started. Press ESC to exit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    boxes, _ = mtcnn.detect(img_rgb)
    faces = mtcnn(img_rgb)

    if boxes is not None and faces is not None:

        for i, box in enumerate(boxes):
            x1, y1, x2, y2 = map(int, box)

            face = faces[i]

            if face is not None:
                face = face.unsqueeze(0)

                embedding = resnet(face.to(device)).detach().cpu().numpy()

                name = "Unknown"
                min_dist = float('inf')

                for j, known_emb in enumerate(known_embeddings):
                    dist = np.linalg.norm(embedding - known_emb)

                    if dist < min_dist:
                        min_dist = dist
                        name = known_names[j]

                # Threshold
                if min_dist > 1.0:
                    name = "Unknown"
                else:
                    mark_attendance(name)

                # Draw rectangle
                color = (255, 0, 0) if name != "Unknown" else (0, 0, 255)

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

                # Put name
                cv2.putText(frame, name, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                            color, 2)

    cv2.imshow("Smart Attendance System", frame)

    key = cv2.waitKey(1)

    if key == 27:   # ESC key
        break

cap.release()
cv2.destroyAllWindows()