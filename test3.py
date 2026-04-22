import time
import cflib.crtp
from cflib.crazyflie import Crazyflie

DRONE_URI = "udp://192.168.43.42:2390"

print("Initializing drivers...")
cflib.crtp.init_drivers()

cf = Crazyflie()

def connected(uri):
    print("✅ CONNECTED")

def failed(uri, msg):
    print("❌ FAILED:", msg)

def disconnected(uri):
    print("🔌 DISCONNECTED")

cf.connected.add_callback(connected)
cf.connection_failed.add_callback(failed)
cf.disconnected.add_callback(disconnected)

print("Opening link...")
cf.open_link(DRONE_URI)

time.sleep(5)

cf.close_link()
print("Done.")