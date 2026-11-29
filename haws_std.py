"""stdlib-only HA websocket helper (no deps): haws_std.py '<json msg>' ... -> prints results; '@file' reads one msg per line"""
import json, os, socket, struct, sys, base64
T = open('/home/claude/ha.env').read().strip().split('=')[-1].strip().strip('"')
s = socket.create_connection(("10.29.1.10", 8123))
s.sendall(("GET /api/websocket HTTP/1.1\r\nHost: 10.29.1.10:8123\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
           f"Sec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
buf = b""
while b"\r\n\r\n" not in buf: buf += s.recv(4096)
buf = buf.split(b"\r\n\r\n", 1)[1]
def rx(n):
    global buf
    while len(buf) < n:
        d = s.recv(65536)
        if not d: raise EOFError
        buf += d
    r, buf = buf[:n], buf[n:]; return r
def recv():
    msg = b""
    while True:
        b1, b2 = rx(2); n = b2 & 127
        if n == 126: n = struct.unpack(">H", rx(2))[0]
        elif n == 127: n = struct.unpack(">Q", rx(8))[0]
        data = rx(n); msg += data
        if b1 & 0x80 and (b1 & 0x0f) in (0, 1, 2): return json.loads(msg)
def send(o):
    p = json.dumps(o).encode(); m = os.urandom(4); n = len(p)
    h = bytes([0x81]) + (bytes([0x80 | n]) if n < 126 else bytes([0xfe]) + struct.pack(">H", n) if n < 65536 else bytes([0xff]) + struct.pack(">Q", n))
    s.sendall(h + m + bytes(c ^ m[i % 4] for i, c in enumerate(p)))
recv(); send({"type": "auth", "access_token": T}); recv()
msgs = [l for a in sys.argv[1:] for l in (open(a[1:]).read().splitlines() if a.startswith("@") else [a]) if l.strip()]
for i, m in enumerate(msgs, 1):  # "@file" = one JSON message per line
    m = json.loads(m); m["id"] = i; send(m)
    while True:
        r = recv()
        if r.get("id") == i: break
    print(json.dumps({"ok": r.get("success"), "error": r.get("error"), "result": r.get("result")}, ensure_ascii=False)[:int(os.environ.get("HAWS_MAX", "3000"))])
