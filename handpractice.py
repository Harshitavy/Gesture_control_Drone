import cv2
import mediapipe as mp
import numpy as np
import time

# ================= SETTINGS =================
JOYSTICK_RADIUS = 100
DEADZONE = 15
PINCH_THRESHOLD = 30
HAND_TIMEOUT = 1.0   # seconds before auto landing

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

flying = False
last_hand_time = time.time()

print("=== PRACTICE MODE ===")
print("RIGHT hand = Movement joystick")
print("LEFT hand = Altitude joystick")
print("Pinch (thumb+index) = Takeoff / Land")
print("If hand disappears -> Auto Landing")
print("ESC to exit")

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    direction_text = "HOVER"
    altitude_text = "ALT HOLD"
    status_text = "LANDED"

    hand_detected = False

    if results.multi_hand_landmarks and results.multi_handedness:

        hand_detected = True
        last_hand_time = time.time()

        for idx, handLms in enumerate(results.multi_hand_landmarks):
            label = results.multi_handedness[idx].classification[0].label
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            px = int(handLms.landmark[9].x * w)
            py = int(handLms.landmark[9].y * h)

            ix = int(handLms.landmark[8].x * w)
            iy = int(handLms.landmark[8].y * h)

            tx = int(handLms.landmark[4].x * w)
            ty = int(handLms.landmark[4].y * h)

            # ===== PINCH TOGGLE =====
            pinch_distance = np.sqrt((ix - tx)**2 + (iy - ty)**2)
            if pinch_distance < PINCH_THRESHOLD:
                flying = not flying
                print("TAKEOFF" if flying else "LAND")
                time.sleep(0.6)

            # ===== RIGHT HAND = MOVEMENT =====
            if label == "Right":

                cv2.circle(frame, (px, py), JOYSTICK_RADIUS, (0,255,0), 2)
                cv2.circle(frame, (px, py), DEADZONE, (255,0,0), 2)

                dx = ix - px
                dy = iy - py
                distance = np.sqrt(dx**2 + dy**2)

                if distance > DEADZONE:

                    power = min(distance / JOYSTICK_RADIUS, 1.0)
                    angle = np.arctan2(-dy, dx) * 180 / np.pi

                    if -45 <= angle <= 45:
                        direction_text = f"RIGHT ->  Power: {power:.2f}"
                    elif 45 < angle < 135:
                        direction_text = f"FORWARD ^  Power: {power:.2f}"
                    elif -135 < angle < -45:
                        direction_text = f"BACK v  Power: {power:.2f}"
                    else:
                        direction_text = f"LEFT <-  Power: {power:.2f}"

                    cv2.line(frame, (px, py), (ix, iy), (0,255,255), 3)
                else:
                    direction_text = "HOVER"

            # ===== LEFT HAND = ALTITUDE =====
            if label == "Left":

                cv2.circle(frame, (px, py), JOYSTICK_RADIUS, (255,0,255), 2)
                cv2.circle(frame, (px, py), DEADZONE, (200,200,200), 2)

                dy = iy - py
                distance = abs(dy)

                if distance > DEADZONE:

                    power = min(distance / JOYSTICK_RADIUS, 1.0)

                    if dy < 0:
                        altitude_text = f"ALT UP ^  Power: {power:.2f}"
                    else:
                        altitude_text = f"ALT DOWN v  Power: {power:.2f}"

                    cv2.line(frame, (px, py), (ix, iy), (255,255,0), 3)
                else:
                    altitude_text = "ALT HOLD"

    # ===== AUTO SAFE LAND (Simulation Only) =====
    if flying and (time.time() - last_hand_time > HAND_TIMEOUT):
        flying = False
        print("Auto Landing (No Hand Detected)")

    status_text = "FLYING" if flying else "LANDED"

    # ===== DISPLAY INFO =====
    cv2.putText(frame, "STATUS: " + status_text,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)

    cv2.putText(frame, "MOVE: " + direction_text,
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

    cv2.putText(frame, "ALT: " + altitude_text,
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,0,0), 2)

    cv2.imshow("Dual Air Joystick - Practice Mode", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()