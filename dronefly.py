import time
import cflib.crtp
from cflib.crazyflie import Crazyflie
from threading import Event

DRONE_URI = "udp://192.168.43.42"

cflib.crtp.init_drivers()
connected = Event()

def connected_cb(uri):
    print("✅ Connected:", uri)
    connected.set()

#cf = Crazyflie()
cf = Crazyflie(rw_cache='./cache')
cf.connected.add_callback(connected_cb)

print("Connecting...")
cf.open_link(DRONE_URI)

connected.wait(timeout=5)

if not connected.is_set():
    print("❌ Connection timeout")
    exit()

print("Starting motor stream...")

HOVER_THRUST = 42000
start_time = time.time()

# Continuous command stream (VERY IMPORTANT)
while time.time() - start_time < 10:

    elapsed = time.time() - start_time

    if elapsed < 2:
        thrust = 0          # arm period
    elif elapsed < 8:
        thrust = 50000      # lift
    else:
        thrust = 0          # land

    cf.commander.send_setpoint(0, 0, 0, thrust)
    time.sleep(0.01)        # 100Hz command rate

cf.commander.send_setpoint(0,0,0,0)
time.sleep(0.5)

cf.close_link()
print("✅ Finished")