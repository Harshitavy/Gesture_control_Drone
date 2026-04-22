import socket

ip = "192.168.43.42"

ports = [8888, 8890, 5000, 14550, 9000, 2390]

for port in ports:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(1)
    try:
        sock.sendto(b'test', (ip, port))
        print(f"Sent packet to port {port}")
    except:
        pass