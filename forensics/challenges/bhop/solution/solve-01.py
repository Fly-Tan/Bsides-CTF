import socket, struct, time

HOST, PORT = "5.182.33.151", 27015

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.settimeout(2)
s.sendto(b"\xff\xff\xff\xffV\xff\xff\xff\xff", (HOST, PORT))
challenge = s.recvfrom(2048)[0][5:9]
s.sendto(b"\xff\xff\xff\xffV" + challenge, (HOST, PORT))

parts = {}
end = time.time() + 4
while time.time() < end:
    try:
        p, _ = s.recvfrom(65535)
    except socket.timeout:
        break
    if p[:4] == b"\xfe\xff\xff\xff" and len(p) >= 9:
        parts[p[8] >> 4] = p[9:]

blob = b"".join(parts[i] for i in sorted(parts))
# Parse the zero-terminated cvar name/value pairs from offset 7.
