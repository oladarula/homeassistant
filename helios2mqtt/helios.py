"""Minimal Helios easyControls Modbus/TCP client (no dependencies).

Protocol (same as openHAB's helioseasycontrols binding): write the ASCII variable
name ("v00104", NUL-terminated) to holding registers starting at 1 on unit 180,
then read the answer ("v00104=21.3") back from the same registers. Writing a value
is a single write of "v00102=2".
"""
import socket, struct, threading, time

class HeliosError(Exception):
    pass

class Helios:
    def __init__(self, host, port=502, unit=180, timeout=5):
        self.host, self.port, self.unit, self.timeout = host, port, unit, timeout
        self.sock, self.tid, self.lock = None, 0, threading.Lock()

    def _connect(self):
        if self.sock is None:
            self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)

    def close(self):
        if self.sock:
            try: self.sock.close()
            finally: self.sock = None

    def _recv(self, n):
        b = b""
        while len(b) < n:
            c = self.sock.recv(n - len(b))
            if not c: raise HeliosError("connection closed")
            b += c
        return b

    def _pdu(self, pdu):
        self.tid = (self.tid + 1) & 0xFFFF
        self.sock.sendall(struct.pack(">HHHB", self.tid, 0, len(pdu) + 1, self.unit) + pdu)
        tid, _, length, _ = struct.unpack(">HHHB", self._recv(7))
        body = self._recv(length - 1)
        if tid != self.tid: raise HeliosError("transaction id mismatch")
        if body[0] & 0x80: raise HeliosError(f"modbus exception {body[1]}")
        return body

    @staticmethod
    def _regs(text):
        b = text.encode("ascii") + b"\0"
        if len(b) % 2: b += b"\0"
        return [b[i] << 8 | b[i + 1] for i in range(0, len(b), 2)]

    def _write(self, text):
        regs = self._regs(text)
        self._pdu(struct.pack(">BHHB", 16, 1, len(regs), 2 * len(regs)) + b"".join(struct.pack(">H", r) for r in regs))

    def _read(self, count):
        body = self._pdu(struct.pack(">BHH", 3, 1, count))
        return body[2:2 + body[1]].split(b"\0")[0].decode("ascii", "replace")

    def get(self, var, count=10, tries=3):
        name = f"v{var:05d}"
        for i in range(tries):
            with self.lock:
                try:
                    self._connect(); self._write(name); ans = self._read(count)
                except (OSError, HeliosError):
                    self.close()
                    if i == tries - 1: raise
                    time.sleep(1); continue
            if ans.startswith(name + "="):   # another client may have swapped the variable in between
                return ans[len(name) + 1:]
            time.sleep(0.3)
        raise HeliosError(f"no consistent answer for {name}")

    def set(self, var, value):
        with self.lock:
            try:
                self._connect(); self._write(f"v{var:05d}={value}")
            except (OSError, HeliosError):
                self.close(); raise
