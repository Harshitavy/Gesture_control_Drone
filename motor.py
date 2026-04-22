import time
import cflib.crtp
from cflib.crazyflie import Crazyflie
from threading import Event

DRONE_URI = "udp://192.168.43.42:2390"

cflib.crtp.init_drivers()

connected_event = Event()

cf = Crazyflie(rw_cache='./cache')

def connected(uri):
    print("✅ Connected:", uri)
    connected_event.set()

def disconnected(uri):
    print("🔌 Disconnected")

def failed(uri, msg):
    print("❌ Failed:", msg)

cf.connected.add_callback(connected)
cf.disconnected.add_callback(disconnected)
cf.connection_failed.add_callback(failed)

print("Opening link...")
cf.open_link(DRONE_URI)

# Wait longer (important)
if not connected_event.wait(timeout=8):
    print("❌ Connection timeout")
    exit()

print("Starting motor test...")

start = time.time()

while time.time() - start < 5:
    cf.commander.send_setpoint(0, 0, 0, 20000)
    time.sleep(0.01)

cf.commander.send_setpoint(0, 0, 0, 0)
time.sleep(0.5)

cf.close_link()
print("✅ Done")