import time
import cflib.crtp
from cflib.crazyflie import Crazyflie
from threading import Event

DRONE_URI = "udp://192.168.43.42:2390"   # use port 2390 for your laptop

cflib.crtp.init_drivers()

connected = Event()

def connected_cb(uri):
    print("✅ Connected:", uri)
    connected.set()

def disconnected_cb(uri):
    print("🔌 Disconnected")

def connection_failed_cb(uri, msg):
    print("❌ Connection failed:", msg)

# create Crazyflie object
cf = Crazyflie(rw_cache='./cache')

cf.connected.add_callback(connected_cb)
cf.disconnected.add_callback(disconnected_cb)
cf.connection_failed.add_callback(connection_failed_cb)

print("Connecting...")
cf.open_link(DRONE_URI)

# wait until connection established
if not connected.wait(timeout=8):
    print("❌ Connection timeout")
    exit()

print("Starting motor stream...")

start_time = time.time()

while time.time() - start_time < 6:

    elapsed = time.time() - start_time

    if elapsed < 2:
        thrust = 0          # arming phase
    elif elapsed < 4:
        thrust = 42000      # lift / hover thrust
    else:
        thrust = 0          # stop

    cf.commander.send_setpoint(0, 0, 0, thrust)
    time.sleep(0.01)        # 100 Hz control rate

# ensure motors stop
cf.commander.send_setpoint(0,0,0,0)

time.sleep(1)   # allow communication thread to finish

cf.close_link()

print("✅ Finished")