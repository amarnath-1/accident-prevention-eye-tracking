import cv2
import serial
import time
import dlib
from scipy.spatial import distance as dist
import numpy as np

COM_PORT        = 'COM3'
EYE_AR_THRESH   = 0.25
CLOSED_THRESH   = 1.5
BUZZER_DURATION = 7

try:
    arduino = serial.Serial(COM_PORT, 9600, timeout=1)
    time.sleep(2)
    arduino.reset_input_buffer()
    print(f"Connected to Arduino on {COM_PORT}")
except Exception as e:
    print(f"Serial connection failed: {e}")
    exit()

detector  = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade  = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye_tree_eyeglasses.xml')

def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

eye_closed_start    = None
buzzer_active_until = 0
alert_active        = False

cap = cv2.VideoCapture(0)
print("System running. Press Q to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Camera error.")
        break

    frame = cv2.flip(frame, 1)
    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray  = cv2.equalizeHist(gray)
    gray  = cv2.GaussianBlur(gray, (5, 5), 0)

    rects           = detector(gray, 0)
    dlib_found_face = len(rects) > 0
    eyes_detected   = False
    current_ear     = 0.0

    for rect in rects:
        shape = predictor(gray, rect)
        shape = [(shape.part(i).x, shape.part(i).y) for i in range(68)]

        right_eye = shape[36:42]
        left_eye  = shape[42:48]

        left_ear    = eye_aspect_ratio(left_eye)
        right_ear   = eye_aspect_ratio(right_eye)
        current_ear = (left_ear + right_ear) / 2.0

        cv2.drawContours(frame, [cv2.convexHull(np.array(left_eye))],  -1, (0, 255, 0), 1)
        cv2.drawContours(frame, [cv2.convexHull(np.array(right_eye))], -1, (0, 255, 0), 1)

        eyes_detected = current_ear >= EYE_AR_THRESH

    if not dlib_found_face:
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        for (x, y, w, h) in faces:
            upper = gray[y:y + int(h / 2), x:x + w]
            eyes  = eye_cascade.detectMultiScale(upper, scaleFactor=1.05,
                                                  minNeighbors=7, minSize=(40, 40))
            if len(eyes) > 0:
                eyes_detected = True
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(frame, (x+ex, y+ey), (x+ex+ew, y+ey+eh), (0, 255, 0), 1)

    current_time = time.time()

    if not eyes_detected:
        if eye_closed_start is None:
            eye_closed_start = current_time
        elif current_time - eye_closed_start > CLOSED_THRESH:
            if not alert_active:
                arduino.write(b'1')
                arduino.flush()
                buzzer_active_until = current_time + BUZZER_DURATION
                alert_active = True
                print("ALERT: Drowsiness detected")
    else:
        eye_closed_start = None
        if alert_active:
            arduino.write(b'0')
            arduino.flush()
            alert_active = False
            print("CLEAR: Driver awake")

    status = "OPEN"      if eyes_detected else "CLOSED"
    color  = (0, 255, 0) if eyes_detected else (0, 0, 255)

    cv2.putText(frame, f"EYES : {status}",          (20, 35),  cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    cv2.putText(frame, f"EAR  : {current_ear:.2f}", (20, 65),  cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    if current_time < buzzer_active_until:
        remaining = int(buzzer_active_until - current_time)
        cv2.putText(frame, "!! WAKE UP !!",              (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)
        cv2.putText(frame, f"Buzzer off in {remaining}s", (20, 135), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

    cv2.imshow("Anti-Sleep Driving System  |  Press Q to quit", frame)
    if cv2.waitKey(1) == ord('q'):
        arduino.write(b'0')
        break

cap.release()
cv2.destroyAllWindows()
arduino.close()
print("System closed.")
