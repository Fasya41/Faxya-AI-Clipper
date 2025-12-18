import cv2
import numpy as np

def smooth_face_positions(video_path, alpha=0.15):
    """
    alpha kecil = lebih halus (0.1–0.2 ideal)
    """
    cap = cv2.VideoCapture(video_path)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    smoothed_x = None
    positions = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5
        )

        if len(faces) > 0:
            x, y, w, h = faces[0]
            center_x = x + w // 2

            if smoothed_x is None:
                smoothed_x = center_x
            else:
                # Exponential Moving Average
                smoothed_x = alpha * center_x + (1 - alpha) * smoothed_x

        if smoothed_x is not None:
            positions.append(int(smoothed_x))
        else:
            positions.append(None)

    cap.release()
    return positions


def generate_zoom_factors(
    total_frames,
    base_zoom=1.0,
    max_zoom=1.12,
    alpha=0.1
):
    """
    Generate smooth zoom in/out
    """
    zooms = []
    z = base_zoom

    for i in range(total_frames):
        target = max_zoom if i % 90 < 45 else base_zoom
        z = alpha * target + (1 - alpha) * z
        zooms.append(round(z, 4))

    return zooms
