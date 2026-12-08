import base64
import json
import os
import socket
import struct
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bridgely.server import BridgeServer, Host, safe_name, unique_path, token_hash  # noqa: E402


class FakeHost(Host):
    def __init__(self, folder):
        self.folder = folder
        self.msgs, self.transfers, self.events = [], [], []
        self.denied = set()

    def allowed(self, perm):
        return perm not in self.denied

    def handle(self, device, msg):
        self.msgs.append(msg)
        return {"t": "ack", "ok": True} if "id" in msg else None

    def incoming_dir(self):
        return self.folder

    def transfer(self, tr):
        self.transfers.append(tr)

    def device_event(self, kind, device):
        self.events.append(kind)

    def stats(self):
        return {"cpu": 12.5}

    def screenshot(self, quality, width, monitor=0):
        return b"\xff\xd8jpeg"

    def fs_roots(self):
        return [("docs", "Belgeler", os.path.join(os.path.dirname(self.folder), "docs"))]

    def thumbnail(self, path, size):
        return b"\xff\xd8thumb"


def http(method, url, body=None, headers=None):
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)


class WS:
    """Minimal WebSocket client (masked frames, like a browser)."""

    def __init__(self, port, token):
        self.s = socket.create_connection(("127.0.0.1", port), timeout=5)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f"GET /api/ws?t={token} HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = self.s.recv(1)
            if not chunk:
                break
            head += chunk
        self.status = int(head.split(b" ")[1]) if head else 0
        self.f = self.s.makefile("rb")

    def send(self, obj, opcode=1):
        data = json.dumps(obj).encode() if opcode == 1 else obj
        mask = os.urandom(4)
        n = len(data)
        head = bytes([0x80 | opcode])
        head += bytes([0x80 | n]) if n < 126 else bytes([0x80 | 126]) + struct.pack("!H", n)
        self.s.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def recv(self):
        b1, b2 = self.f.read(2)
        n = b2 & 0x7F
        if n == 126:
            n = struct.unpack("!H", self.f.read(2))[0]
        elif n == 127:
            n = struct.unpack("!Q", self.f.read(8))[0]
        data = self.f.read(n)
        return json.loads(data) if b1 & 0x0F == 1 else (b1 & 0x0F, data)

    def close(self):
        self.s.close()


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.host = FakeHost(os.path.join(self.tmp, "in"))
        self.srv = BridgeServer(self.host, port=0)
        self.port = self.srv.start()
        self.base = f"http://127.0.0.1:{self.port}"

    def tearDown(self):
        self.srv.stop()

    def pair(self):
        code, body, _ = http("POST", self.base + "/api/pair",
                             json.dumps({"code": self.srv.pair_code, "name": "Test phone"}).encode(),
                             {"Content-Type": "application/json"})
        self.assertEqual(code, 200)
        return json.loads(body)["token"]

    def test_static_and_info(self):
        code, body, h = http("GET", self.base + "/")
        self.assertEqual(code, 200)
        self.assertIn(b"Bridgely", body)
        self.assertTrue(h["Content-Type"].startswith("text/html"))
        code, body, _ = http("GET", self.base + "/app.js")
        self.assertEqual(code, 200)
        code, body, _ = http("GET", self.base + "/api/info")
        info = json.loads(body)
        self.assertFalse(info["paired"])
        self.assertNotIn("pc", info)  # no PC details before pairing
        self.assertEqual(http("GET", self.base + "/../server.py")[0], 401)

    def test_pairing(self):
        bad = http("POST", self.base + "/api/pair", json.dumps({"code": "nope"}).encode())[0]
        self.assertEqual(bad, 403)
        tok = self.pair()
        self.assertIn(token_hash(tok), self.srv.devices)
        self.assertNotIn(tok, json.dumps(self.srv.devices))  # only the hash is kept
        self.assertIn("paired", self.host.events)
        code, body, _ = http("GET", self.base + "/api/info", headers={"X-Token": tok})
        self.assertTrue(json.loads(body)["paired"])

    def test_pairing_rate_limit(self):
        for _ in range(12):
            http("POST", self.base + "/api/pair", json.dumps({"code": "x"}).encode())
        code = http("POST", self.base + "/api/pair", json.dumps({"code": self.srv.pair_code}).encode())[0]
        self.assertEqual(code, 429)

    def test_auth_required(self):
        self.assertEqual(http("GET", self.base + "/api/screen")[0], 401)
        self.assertEqual(http("POST", self.base + "/api/upload", b"x", {"X-Name": "a.txt"})[0], 401)
        ws = WS(self.port, "wrong")
        self.assertEqual(ws.status, 401)
        ws.close()

    def test_websocket_flow(self):
        tok = self.pair()
        ws = WS(self.port, tok)
        self.assertEqual(ws.status, 101)
        hello = ws.recv()
        self.assertEqual(hello["t"], "hello")
        self.assertEqual(hello["device"]["name"], "Test phone")
        ws.send({"t": "ping", "ts": 5})
        self.assertEqual(ws.recv(), {"t": "pong", "ts": 5})
        ws.send({"t": "move", "dx": 3, "dy": -2})
        ws.send({"t": "key", "k": "enter", "id": 7})
        ack = ws.recv()
        self.assertEqual(ack["re"], 7)
        self.assertTrue(ack["ok"])
        self.assertEqual(self.host.msgs[0]["t"], "move")
        ws.send({"t": "sub", "topics": ["stats"]})
        self.assertEqual(ws.recv()["cpu"], 12.5)
        ws.send(b"hi", opcode=9)  # ping frame -> pong frame
        self.assertEqual(ws.recv(), (0xA, b"hi"))
        self.srv.push_clip("merhaba dünya")
        self.assertEqual(ws.recv()["s"], "merhaba dünya")
        ws.close()

    def test_big_ws_message(self):
        tok = self.pair()
        ws = WS(self.port, tok)
        ws.recv()
        text = "ş" * 3000
        ws.send({"t": "text", "s": text, "id": 1})
        self.assertTrue(ws.recv()["ok"])
        self.assertEqual(self.host.msgs[-1]["s"], text)
        ws.close()

    def test_upload(self):
        tok = self.pair()
        data = os.urandom(700_000)
        code, body, _ = http("POST", self.base + "/api/upload", data,
                             {"X-Token": tok, "X-Name": "f%C3%B6to%20..%2F..%2Fx.jpg"})
        self.assertEqual(code, 200)
        name = json.loads(body)["name"]
        self.assertEqual(name, "x.jpg")  # path parts stripped
        with open(os.path.join(self.host.folder, name), "rb") as f:
            self.assertEqual(f.read(), data)
        code, body, _ = http("POST", self.base + "/api/upload", b"abc", {"X-Token": tok, "X-Name": "x.jpg"})
        self.assertEqual(json.loads(body)["name"], "x (1).jpg")
        self.assertEqual(self.host.transfers[-1]["state"], "done")

    def test_upload_denied(self):
        tok = self.pair()
        self.host.denied.add("files")
        code = http("POST", self.base + "/api/upload", b"abc", {"X-Token": tok, "X-Name": "a"})[0]
        self.assertEqual(code, 403)

    def test_outbox_download(self):
        tok = self.pair()
        path = os.path.join(self.tmp, "Rapor Şubat.pdf")
        with open(path, "wb") as f:
            f.write(b"%PDF" + b"0" * 5000)
        item = self.srv.add_outbox(path)
        self.assertNotIn("path", self.srv.public_outbox()[0])
        code, body, h = http("GET", f"{self.base}/api/file/{item['id']}?t={tok}")
        self.assertEqual(code, 200)
        self.assertEqual(len(body), 5004)
        self.assertIn("UTF-8''Rapor%20%C5%9Eubat.pdf", h["Content-Disposition"])
        self.assertEqual(http("GET", f"{self.base}/api/file/{item['id']}?t=bad")[0], 401)
        self.assertEqual(http("GET", f"{self.base}/api/file/nope?t={tok}")[0], 404)

    def test_screen(self):
        tok = self.pair()
        code, body, h = http("GET", f"{self.base}/api/screen?t={tok}&q=50&w=800")
        self.assertEqual(code, 200)
        self.assertEqual(h["Content-Type"], "image/jpeg")
        self.host.denied.add("screen")
        self.assertEqual(http("GET", f"{self.base}/api/screen?t={tok}")[0], 403)

    def test_remove_device_kicks_socket(self):
        tok = self.pair()
        ws = WS(self.port, tok)
        hello = ws.recv()
        self.srv.remove_device(hello["device"]["id"])
        self.assertEqual(ws.recv()["t"], "unpaired")
        self.assertEqual(http("GET", f"{self.base}/api/screen?t={tok}")[0], 401)
        ws.close()

    def test_forget_from_phone(self):
        tok = self.pair()
        ws = WS(self.port, tok)
        ws.recv()
        ws.send({"t": "forget", "id": 1})
        time.sleep(0.3)
        self.assertEqual(self.srv.devices, {})
        ws.close()


class MoreServerTest(ServerTest):
    def test_resume_upload(self):
        tok = self.pair()
        data = os.urandom(300_000)
        h = {"X-Token": tok, "X-Name": "video.mp4", "X-Key": "abcdef123456", "X-Total": str(len(data))}
        code, body, _ = http("POST", self.base + "/api/upload", data[:100_000], {**h, "X-Offset": "0"})
        self.assertEqual(json.loads(body)["offset"], 100_000)
        code, body, _ = http("GET", self.base + "/api/upload?key=abcdef123456", headers={"X-Token": tok})
        self.assertEqual(json.loads(body)["offset"], 100_000)
        code, body, _ = http("POST", self.base + "/api/upload", data[50_000:], {**h, "X-Offset": "50000"})
        self.assertEqual(code, 409)
        self.assertEqual(json.loads(body)["offset"], 100_000)
        code, body, _ = http("POST", self.base + "/api/upload", data[100_000:], {**h, "X-Offset": "100000"})
        self.assertEqual(json.loads(body)["name"], "video.mp4")
        with open(os.path.join(self.host.folder, "video.mp4"), "rb") as f:
            self.assertEqual(f.read(), data)
        code, body, _ = http("POST", self.base + "/api/upload/check", json.dumps({"keys": ["abcdef123456", "zzzzzzzz9"]}).encode(),
                             {"X-Token": tok})
        self.assertEqual(json.loads(body)["done"], ["abcdef123456"])
        code, body, _ = http("POST", self.base + "/api/upload", data, {**h, "X-Offset": "0"})
        self.assertTrue(json.loads(body)["already"])  # the same photo is not stored twice

    def test_backup_folder(self):
        tok = self.pair()
        http("POST", self.base + "/api/upload", b"img", {"X-Token": tok, "X-Name": "IMG_1.jpg", "X-Key": "bkp00000001",
                                                          "X-Folder": "backup"})
        found = [os.path.join(r, f) for r, _, fs in os.walk(self.host.folder) for f in fs]
        self.assertTrue(any("Telefon yedeği" in x and x.endswith("IMG_1.jpg") for x in found))

    def test_file_browser(self):
        tok = self.pair()
        docs = os.path.join(self.tmp, "docs")
        os.makedirs(os.path.join(docs, "Alt klasör"))
        with open(os.path.join(docs, "not.txt"), "w") as f:
            f.write("merhaba")
        open(os.path.join(docs, "desktop.ini"), "w").close()
        hd = {"X-Token": tok}
        roots = json.loads(http("GET", self.base + "/api/fs", headers=hd)[1])["roots"]
        self.assertEqual(roots[0]["name"], "Belgeler")
        listing = json.loads(http("GET", self.base + "/api/fs?p=docs", headers=hd)[1])
        self.assertEqual([i["name"] for i in listing["items"]], ["Alt klasör", "not.txt"])
        code, body, _ = http("GET", self.base + "/api/fs/get?p=docs/not.txt", headers=hd)
        self.assertEqual(body, b"merhaba")
        self.assertEqual(http("GET", self.base + "/api/fs/get?p=docs/../../etc/passwd", headers=hd)[0], 404)
        self.assertEqual(http("GET", self.base + "/api/fs?p=nope", headers=hd)[0], 404)
        self.host.denied.add("browse")
        self.assertEqual(http("GET", self.base + "/api/fs?p=docs", headers=hd)[0], 403)

    def test_stream(self):
        tok = self.pair()
        s = socket.create_connection(("127.0.0.1", self.port), timeout=5)
        s.sendall(f"GET /api/stream?t={tok}&fps=10 HTTP/1.1\r\nHost: x\r\n\r\n".encode())
        buf = b""
        while buf.count(b"--frame") < 2:
            buf += s.recv(4096)
        s.close()
        self.assertIn(b"multipart/x-mixed-replace", buf)
        self.assertIn(b"\xff\xd8jpeg", buf)


class NameTest(unittest.TestCase):
    def test_safe_name(self):
        self.assertEqual(safe_name("../../etc/passwd"), "passwd")
        self.assertEqual(safe_name("C:\\Windows\\a.exe"), "a.exe")
        self.assertEqual(safe_name('a<b>:"c"|?*.txt'), "a_b___c____.txt")
        self.assertEqual(safe_name("CON.txt"), "_CON.txt")
        self.assertEqual(safe_name("..."), "dosya")
        self.assertEqual(safe_name("Fotoğraf 1.HEIC"), "Fotoğraf 1.HEIC")
        self.assertTrue(len(safe_name("x" * 400 + ".jpeg")) <= 180)
        self.assertTrue(safe_name("x" * 400 + ".jpeg").endswith(".jpeg"))

    def test_unique_path(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "a.txt"), "w").close()
        self.assertTrue(unique_path(d, "a.txt").endswith("a (1).txt"))


if __name__ == "__main__":
    unittest.main()
