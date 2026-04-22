import socket

DRONE_IP = "192.168.43.42"
DRONE_PORT = 5000

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((DRONE_IP, DRONE_PORT))

print("Listening...")

while True:
    data, addr = sock.recvfrom(1024)
    print("Received:", data)