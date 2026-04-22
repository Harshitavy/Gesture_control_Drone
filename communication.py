import time
import cflib.crtp
from cflib.crazyflie import Crazyflie

#DRONE_URI = "udp://192.168.43.42"
DRONE_URI = "udp://192.168.43.42:2390"
cflib.crtp.init_drivers()
cf = Crazyflie()

print("Connecting...")
cf.open_link(DRONE_URI)

time.sleep(2)

if cf.is_connected():
    print("✅ Drone Connected Successfully")
else:
    print("❌ Connection Failed")

cf.close_link()