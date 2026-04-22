import time
import cflib.crtp
from cflib.crazyflie import Crazyflie

#DRONE_URI = "udp://192.168.43.42"
DRONE_URI = "udp://192.168.43.42:2390"
print("Initializing drivers...")
cflib.crtp.init_drivers()

cf = Crazyflie()

def connected(link_uri):
    print("✅ Connected to LiteWing!")

def connection_failed(link_uri, msg):
    print("❌ Connection failed:", msg)

def disconnected(link_uri):
    print("🔌 Disconnected")

cf.connected.add_callback(connected)
cf.connection_failed.add_callback(connection_failed)
cf.disconnected.add_callback(disconnected)

print("Opening link...")
cf.open_link(DRONE_URI)

time.sleep(5)

cf.close_link()
print("Done.")