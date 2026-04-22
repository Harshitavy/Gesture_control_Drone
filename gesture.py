import serial
import time
import cflib.crtp
from cflib.crazyflie import Crazyflie
from threading import Event

# ================= CONFIG =================
ESP32_PORT = "COM4"      # CHANGE IF NEEDED
BAUDRATE = 115200
DRONE_URI = "udp://192.168.43.42"

HOVER_THRUST = 39000     # Reduced hover
TAKEOFF_RAMP_TIME = 2.0
SCALE = 2.0              # Less aggressive
DEADZONE = 1.0
TILT_LIMIT = 15          # Max tilt degrees

# ==========================================

cflib.crtp.init_drivers()
connected = Event()

def connected_cb(uri):
    print("✅ Connected:", uri)
    connected.set()

cf = Crazyflie()
cf.connected.add_callback(connected_cb)

print("Connecting...")
cf.open_link(DRONE_URI)
connected.wait(timeout=5)

if not connected.is_set():
    print("❌ Connection failed")
    exit()

print("Opening ESP32 Bluetooth...")
ser = serial.Serial(ESP32_PORT, BAUDRATE)
time.sleep(2)

print("🟢 System Ready")
print("Dark → Takeoff")
print("Bright → Land")

flying = False
current_thrust = 0

try:
    while True:

        roll = 0
        pitch = 0
        ldr = 0

        if ser.in_waiting:
            line = ser.readline().decode(errors='ignore').strip()

            if "," in line:
                parts = line.split(",")

                if len(parts) >= 3:
                    try:
                        x = float(parts[0])
                        y = float(parts[1])
                        ldr = int(parts[2])

                        if abs(x) > DEADZONE:
                            pitch = x * SCALE
                        if abs(y) > DEADZONE:
                            roll = y * SCALE

                    except:
                        pass

        # Clamp tilt to prevent flip
        roll = max(min(roll, TILT_LIMIT), -TILT_LIMIT)
        pitch = max(min(pitch, TILT_LIMIT), -TILT_LIMIT)

        # ---------- TAKEOFF ----------
        if ldr == 1 and not flying:
            print("🚁 Takeoff")
            flying = True
            start = time.time()
            while time.time() - start < TAKEOFF_RAMP_TIME:
                progress = (time.time() - start) / TAKEOFF_RAMP_TIME
                current_thrust = int(20000 + progress * (HOVER_THRUST - 20000))
                cf.commander.send_setpoint(0,0,0,current_thrust)
                time.sleep(0.02)

        # ---------- LAND ----------
        elif ldr == 0 and flying:
            print("🛑 Landing")
            flying = False
            for thrust in range(current_thrust, 20000, -600):
                cf.commander.send_setpoint(0,0,0,thrust)
                time.sleep(0.04)
            current_thrust = 0

        # ---------- FLIGHT ----------
        if flying:
            cf.commander.send_setpoint(roll, pitch, 0, HOVER_THRUST)
        else:
            cf.commander.send_setpoint(0,0,0,0)

        time.sleep(0.01)   # 100Hz stream

except KeyboardInterrupt:
    print("\n🛑 Emergency Landing")
    for thrust in range(HOVER_THRUST, 20000, -600):
        cf.commander.send_setpoint(0,0,0,thrust)
        time.sleep(0.04)

    cf.commander.send_setpoint(0,0,0,0)
    time.sleep(0.5)
    cf.close_link()
    print("✅ Disconnected")