import cv2
import mediapipe as mp
import numpy as np
import time
import cflib.crtp
from cflib.crazyflie import Crazyflie
from threading import Event

# ================= SETTINGS =================
DRONE_URI = "udp://192.168.43.42"

BASE_THRUST = 37000
MAX_THRUST = 42000
MIN_THRUST = 34000

TILT_LIMIT = 15
SMOOTHING = 0.2

# PID gains (light stabilization)
KP = 0.6
KD = 0.3

# ================= DRONE CONNECTION =================
cflib.crtp.init_drivers()
connected = Event()

def connected_cb(uri):
    print("✅ Connected:", uri)
    connected.set()

cf = Crazyflie()
cf.connected.add_callback(connected_cb)

print("Connecting...")
cf.open_link(DRONE_URI)
connected.wait(5)

if not connected.is_set():
    print("Connection failed")
    exit()

print("🚀 Drone Ready")

# ================= MEDIAPIPE =================
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

flying = False
roll_smooth = 0
pitch_smooth = 0
prev_roll = 0
prev_pitch = 0

def is_fist(hand_landmarks):
    tips = [8, 12, 16, 20]
    folded = 0
    for tip in tips:
        if hand_landmarks.landmark[tip].y > hand_landmarks.landmark[tip-2].y:
            folded += 1
    return folded >= 3

def is_open_palm(hand_landmarks):
    tips = [8, 12, 16, 20]
    extended = 0
    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip-2].y:
            extended += 1
    return extended >= 3

print("Right Open Palm → Takeoff")
print("Right Fist → Land")
print("Left Hand Distance → Altitude")

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    roll = 0
    pitch = 0
    thrust = BASE_THRUST

    if results.multi_hand_landmarks and results.multi_handedness:

        for idx, handLms in enumerate(results.multi_hand_landmarks):
            label = results.multi_handedness[idx].classification[0].label

            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            # ===== RIGHT HAND = DIRECTION =====
            if label == "Right":

                cx = int(handLms.landmark[9].x * w)
                cy = int(handLms.landmark[9].y * h)

                roll = np.interp(cx, [0, w], [-TILT_LIMIT, TILT_LIMIT])
                pitch = np.interp(cy, [0, h], [TILT_LIMIT, -TILT_LIMIT])

                if is_open_palm(handLms) and not flying:
                    print("🚁 Takeoff")
                    flying = True
                    for t in range(20000, BASE_THRUST, 800):
                        cf.commander.send_setpoint(0,0,0,t)
                        time.sleep(0.02)

                if is_fist(handLms) and flying:
                    print("🛑 Landing")
                    flying = False
                    for t in range(BASE_THRUST, 20000, -800):
                        cf.commander.send_setpoint(0,0,0,t)
                        time.sleep(0.02)

            # ===== LEFT HAND = ALTITUDE =====
            if label == "Left":

                wrist = handLms.landmark[0]
                tip = handLms.landmark[12]

                distance = abs(wrist.y - tip.y)

                thrust = np.interp(distance, [0.05, 0.25], [MIN_THRUST, MAX_THRUST])

    # ===== SMOOTHING FILTER =====
    roll_smooth = roll_smooth * (1-SMOOTHING) + roll * SMOOTHING
    pitch_smooth = pitch_smooth * (1-SMOOTHING) + pitch * SMOOTHING

    # ===== PID DAMPING =====
    roll_output = KP * roll_smooth + KD * (roll_smooth - prev_roll)
    pitch_output = KP * pitch_smooth + KD * (pitch_smooth - prev_pitch)

    prev_roll = roll_smooth
    prev_pitch = pitch_smooth

    roll_output = max(min(roll_output, TILT_LIMIT), -TILT_LIMIT)
    pitch_output = max(min(pitch_output, TILT_LIMIT), -TILT_LIMIT)

    # ===== SEND COMMAND =====
    if flying:
        cf.commander.send_setpoint(roll_output, pitch_output, 0, int(thrust))
    else:
        cf.commander.send_setpoint(0,0,0,0)

    cv2.imshow("Advanced Vision Drone Control", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

    time.sleep(0.01)

cap.release()
cv2.destroyAllWindows()
cf.commander.send_setpoint(0,0,0,0)
time.sleep(0.5)
cf.close_link()
print("✅ Disconnected")