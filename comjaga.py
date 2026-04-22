import cflib.crtp
from cflib.crazyflie import Crazyflie
from threading import Event

DRONE_URI = "udp://192.168.43.42:14550"

cflib.crtp.init_drivers()
connected = Event()

def connected_cb(uri):
    print("Connected:", uri)
    connected.set()

cf = Crazyflie()
cf.connected.add_callback(connected_cb)

print("Connecting...")
cf.open_link(DRONE_URI)

connected.wait(5)

if connected.is_set():
    print("SUCCESS")
else:
    print("FAILED")

cf.close_link()