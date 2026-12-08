"""The LAN side of Bridgely.

One ThreadingHTTPServer serves the phone app, pairs phones, keeps a WebSocket
control channel per phone and moves files in both directions. It knows nothing
about Qt or Windows: everything that touches the PC goes through a ``Host``.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import secrets
import socket
import struct
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WEB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
CHUNK = 256 * 1024
STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/app.css": ("app.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
    "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
    "/deck_icons.json": ("deck_icons.json", "application/json"),
}
PERMS = ("files", "clipboard", "input", "media", "power", "screen", "stats", "browse", "deck", "apps")
KEY_RE = re.compile(r"^[A-Za-z0-9_-]{8,80}$")
HIDDEN = {"desktop.ini", "thumbs.db", "$recycle.bin", "system volume information"}


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


_BAD = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def safe_name(name: str) -> str:
    """A file name that is safe to create inside the downloads folder."""
    name = (name or "").replace("\\", "/").split("/")[-1]
    name = _BAD.sub("_", name).strip().strip(".")
    stem, dot, ext = name.rpartition(".")
    if not dot:
        stem, ext = name, ""
    if stem.upper() in _RESERVED:
        stem = "_" + stem
    name = stem + (("." + ext) if dot else "")
    if len(name) > 180:
        keep = ("." + ext[:20]) if dot else ""
        name = name[:180 - len(keep)] + keep
    return name or "dosya"


def unique_path(folder: str, name: str) -> str:
    stem, ext = os.path.splitext(name)
    path = os.path.join(folder, name)
    n = 1
    while os.path.exists(path) or os.path.exists(path + ".part"):
        path = os.path.join(folder, f"{stem} ({n}){ext}")
        n += 1
    return path


class Host:
    """What the server needs from the PC. The app overrides these; tests use the defaults."""

    def allowed(self, perm: str) -> bool:
        return True

    def info(self) -> dict:
        return {"name": socket.gethostname(), "accent": "#4cc2ff", "version": "dev", "lang": "tr"}

    def handle(self, device: dict, msg: dict) -> dict | None:
        """A control message from a phone (mouse, keys, media, power, clipboard…)."""
        return None

    def device_event(self, kind: str, device: dict) -> None:
        """kind: paired, online, offline, removed."""

    def devices_changed(self, devices: dict) -> None:
        """Persist the paired-device table."""

    def stats(self) -> dict:
        return {}

    def screenshot(self, quality: int, width: int, monitor: int = 0) -> bytes | None:
        return None

    def hello_extra(self) -> dict:
        """Anything else the phone should get on connect (deck, monitors, apps…)."""
        return {}

    def fs_roots(self) -> list[tuple[str, str, str]]:
        """Folders the phone may browse: (id, display name, path)."""
        return []

    def thumbnail(self, path: str, size: int) -> bytes | None:
        return None

    def app_icon(self, app_id: str) -> bytes | None:
        return None

    def backup_dir(self) -> str:
        return os.path.join(self.incoming_dir(), "Telefon yedeği", time.strftime("%Y-%m"))

    def scheduled(self) -> float | None:
        """When a timed shutdown will happen (epoch seconds), if one is set."""
        return None

    def incoming_dir(self) -> str:
        return os.path.join(os.path.expanduser("~"), "Downloads", "Bridgely")

    def transfer(self, tr: dict) -> None:
        """Progress of a file moving either way (called often, throttled)."""

    def icon_png(self, size: int) -> bytes:
        return base64.b64decode(  # 1x1 transparent PNG
            b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=")


class Client:
    def __init__(self, sock: socket.socket, device: dict):
        self.sock = sock
        self.device = device
        self.lock = threading.Lock()
        self.subs: set[str] = set()
        self.alive = True

    def send(self, msg: dict) -> bool:
        data = json.dumps(msg, ensure_ascii=False).encode()
        return self.send_frame(0x1, data)

    def send_frame(self, opcode: int, data: bytes) -> bool:
        n = len(data)
        if n < 126:
            head = struct.pack("!BB", 0x80 | opcode, n)
        elif n < 65536:
            head = struct.pack("!BBH", 0x80 | opcode, 126, n)
        else:
            head = struct.pack("!BBQ", 0x80 | opcode, 127, n)
        try:
            with self.lock:
                self.sock.sendall(head + data)
            return True
        except OSError:
            self.alive = False
            return False


def _read_exact(rfile, n: int) -> bytes:
    buf = b""
    while len(buf) < n:
        part = rfile.read(n - len(buf))
        if not part:
            raise ConnectionError("closed")
        buf += part
    return buf


def read_frame(rfile, limit: int = 1 << 20) -> tuple[int, bytes]:
    """One complete WebSocket message (continuation frames joined)."""
    opcode, payload = None, b""
    while True:
        b1, b2 = _read_exact(rfile, 2)
        fin, op = b1 & 0x80, b1 & 0x0F
        masked, n = b2 & 0x80, b2 & 0x7F
        if n == 126:
            n = struct.unpack("!H", _read_exact(rfile, 2))[0]
        elif n == 127:
            n = struct.unpack("!Q", _read_exact(rfile, 8))[0]
        if n + len(payload) > limit:
            raise ConnectionError("frame too large")
        mask = _read_exact(rfile, 4) if masked else b""
        data = _read_exact(rfile, n)
        if masked:
            data = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
        if op >= 0x8:  # control frames may interleave
            return op, data
        if op != 0:
            opcode = op
        payload += data
        if fin:
            return opcode or 0x1, payload


class BridgeServer:
    def __init__(self, host: Host, devices: dict | None = None, port: int = 47321, state_dir: str | None = None):
        self.host = host
        self.state_path = os.path.join(state_dir, "uploads.json") if state_dir else None
        self.uploads = {"partial": {}, "done": {}}
        if self.state_path:
            try:
                with open(self.state_path, encoding="utf-8") as f:
                    loaded = json.load(f)
                self.uploads["partial"].update(loaded.get("partial", {}))
                self.uploads["done"].update(loaded.get("done", {}))
            except (OSError, ValueError):
                pass
        self.devices: dict = devices if devices is not None else {}
        self.port = port
        self.pair_code = secrets.token_urlsafe(9)
        self.clients: list[Client] = []
        self.outbox: list[dict] = []
        self.last_clip = None
        self._httpd: ThreadingHTTPServer | None = None
        self._lock = threading.Lock()
        self._fails: list[float] = []
        self._stop = threading.Event()

    # ------------------------------------------------------------ lifecycle
    def start(self) -> int:
        handler = self._make_handler()
        last = None
        for port in (self.port, self.port + 1, self.port + 2, 0):
            try:
                self._httpd = ThreadingHTTPServer(("0.0.0.0", port), handler)
                break
            except OSError as exc:
                last = exc
        else:
            raise last  # type: ignore[misc]
        self._httpd.daemon_threads = True
        self.port = self._httpd.server_address[1]
        threading.Thread(target=self._httpd.serve_forever, daemon=True, name="bridgely-http").start()
        threading.Thread(target=self._stats_loop, daemon=True, name="bridgely-stats").start()
        return self.port

    def stop(self) -> None:
        self._stop.set()
        for c in list(self.clients):
            c.send_frame(0x8, b"")
            try:
                c.sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        if self._httpd:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None

    @property
    def running(self) -> bool:
        return self._httpd is not None

    def new_pair_code(self) -> str:
        self.pair_code = secrets.token_urlsafe(9)
        return self.pair_code

    def pair_url(self, ip: str) -> str:
        return f"http://{ip}:{self.port}/#k={self.pair_code}"

    # ------------------------------------------------------------ devices
    def device_for(self, token: str | None) -> dict | None:
        if not token:
            return None
        return self.devices.get(token_hash(token))

    def remove_device(self, dev_id: str) -> None:
        with self._lock:
            for key, dev in list(self.devices.items()):
                if dev.get("id") == dev_id:
                    del self.devices[key]
                    for c in list(self.clients):
                        if c.device.get("id") == dev_id:
                            c.send({"t": "unpaired"})
                            c.send_frame(0x8, b"")
                            c.alive = False
                            try:
                                c.sock.shutdown(socket.SHUT_RDWR)
                            except OSError:
                                pass
                    self.host.device_event("removed", dev)
        self.host.devices_changed(self.devices)

    def online_ids(self) -> set[str]:
        return {c.device.get("id") for c in self.clients if c.alive}

    def pair(self, code: str, name: str, platform: str) -> dict | None:
        now = time.time()
        with self._lock:
            self._fails = [t for t in self._fails if now - t < 60]
            if len(self._fails) >= 12:
                return {"error": "busy"}
            if not code or not secrets.compare_digest(code, self.pair_code):
                self._fails.append(now)
                return None
            token = secrets.token_urlsafe(24)
            dev = {"id": secrets.token_hex(6), "name": (name or "Telefon")[:40], "platform": platform[:20],
                   "paired": now, "seen": now}
            self.devices[token_hash(token)] = dev
        self.host.devices_changed(self.devices)
        self.host.device_event("paired", dev)
        return {"token": token, "device": dev}

    # ------------------------------------------------------------ pushes
    def has_sub(self, topic: str) -> bool:
        return any(c.alive and topic in c.subs for c in self.clients)

    def broadcast(self, msg: dict, sub: str | None = None) -> None:
        for c in list(self.clients):
            if c.alive and (sub is None or sub in c.subs):
                c.send(msg)

    def send_to(self, dev_id: str | None, msg: dict) -> None:
        for c in list(self.clients):
            if c.alive and (dev_id is None or c.device.get("id") == dev_id):
                c.send(msg)

    def push_clip(self, text: str) -> None:
        self.last_clip = {"s": text[:100_000], "ts": time.time()}
        if self.host.allowed("clipboard"):
            self.broadcast({"t": "clip", **self.last_clip})

    def add_outbox(self, path: str) -> dict | None:
        if not os.path.isfile(path):
            return None
        item = {"id": secrets.token_hex(6), "name": os.path.basename(path), "size": os.path.getsize(path),
                "added": time.time(), "path": path}
        self.outbox.insert(0, item)
        self.broadcast({"t": "outbox", "items": self.public_outbox(), "new": item["id"]})
        return item

    def remove_outbox(self, item_id: str) -> None:
        self.outbox = [o for o in self.outbox if o["id"] != item_id]
        self.broadcast({"t": "outbox", "items": self.public_outbox()})

    def public_outbox(self) -> list[dict]:
        return [{k: v for k, v in o.items() if k != "path"} for o in self.outbox]

    def _stats_loop(self) -> None:
        while not self._stop.wait(1.5):
            if any("stats" in c.subs for c in self.clients) and self.host.allowed("stats"):
                try:
                    s = self.host.stats()
                except Exception:
                    continue
                self.broadcast({"t": "stats", **s}, sub="stats")

    def hello(self, dev: dict) -> dict:
        perms = {p: self.host.allowed(p) for p in PERMS}
        extra = {}
        try:
            extra = self.host.hello_extra() or {}
        except Exception:
            pass
        return {**extra, "t": "hello", "pc": self.host.info(), "perms": perms, "device": dev,
                "outbox": self.public_outbox(), "scheduled": self.host.scheduled(),
                "clip": self.last_clip if perms["clipboard"] else None}

    # ------------------------------------------------------------ http
    def _make_handler(self):
        srv = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            server_version = "Bridgely"

            def log_message(self, *args):
                pass

            # -- helpers
            def _send(self, code: int, body: bytes = b"", ctype: str = "application/json",
                      headers: dict | None = None):
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                for k, v in (headers or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(body)

            def _json(self, code: int, obj) -> None:
                self._send(code, json.dumps(obj, ensure_ascii=False).encode())

            def _query(self) -> dict:
                q = urllib.parse.urlparse(self.path).query
                return {k: v[0] for k, v in urllib.parse.parse_qs(q).items()}

            def _device(self) -> dict | None:
                tok = self.headers.get("X-Token") or self._query().get("t")
                dev = srv.device_for(tok)
                if dev:
                    dev["seen"] = time.time()
                return dev

            def _body_json(self, limit: int = 1 << 16) -> dict:
                n = int(self.headers.get("Content-Length") or 0)
                if n > limit:
                    raise ValueError("too large")
                raw = self.rfile.read(n) if n else b"{}"
                return json.loads(raw.decode("utf-8") or "{}")

            # -- routes
            def do_GET(self):
                path = urllib.parse.urlparse(self.path).path
                if path in STATIC:
                    fname, ctype = STATIC[path]
                    try:
                        with open(os.path.join(WEB_DIR, fname), "rb") as f:
                            body = f.read()
                    except OSError:
                        return self._send(404, b"missing", "text/plain")
                    return self._send(200, body, ctype)
                m = re.fullmatch(r"/icon-(\d+)\.png", path)
                if m and m.group(1) in ("180", "192", "512"):
                    return self._send(200, srv.host.icon_png(int(m.group(1))), "image/png",
                                      {"Cache-Control": "max-age=86400"})
                if path == "/api/info":
                    dev = self._device()
                    info = srv.host.info()
                    out = {"app": "bridgely", "version": info.get("version"), "accent": info.get("accent"),
                           "paired": bool(dev)}
                    if dev:
                        out.update(pc=info, device=dev)
                    return self._json(200, out)
                if path == "/api/ws":
                    return self._websocket()
                dev = self._device()
                if not dev:
                    return self._json(401, {"error": "unpaired"})
                if path.startswith("/api/file/"):
                    return self._download(path.rsplit("/", 1)[-1], dev)
                if path in ("/api/screen", "/api/stream"):
                    if not srv.host.allowed("screen"):
                        return self._json(403, {"error": "denied"})
                    q = self._query()
                    try:
                        quality = max(20, min(92, int(q.get("q", 60))))
                        width = max(320, min(3840, int(q.get("w", 1280))))
                        mon = max(0, min(16, int(q.get("mon", 0))))
                        fps = max(1, min(15, int(q.get("fps", 8))))
                    except ValueError:
                        quality, width, mon, fps = 60, 1280, 0, 8
                    if path == "/api/stream":
                        return self._stream(quality, width, mon, fps)
                    img = srv.host.screenshot(quality, width, mon)
                    if not img:
                        return self._json(503, {"error": "unavailable"})
                    return self._send(200, img, "image/jpeg")
                if path == "/api/upload":
                    key = self._query().get("key", "")
                    return self._json(200, srv.upload_status(key))
                if path.startswith("/api/fs"):
                    if not srv.host.allowed("browse"):
                        return self._json(403, {"error": "denied"})
                    return self._fs(path)
                if path.startswith("/api/appicon/"):
                    png = srv.host.app_icon(path.rsplit("/", 1)[-1])
                    if not png:
                        return self._json(404, {"error": "none"})
                    return self._send(200, png, "image/png", {"Cache-Control": "max-age=86400"})
                return self._json(404, {"error": "not found"})

            do_HEAD = do_GET

            def do_POST(self):
                path = urllib.parse.urlparse(self.path).path
                if path == "/api/pair":
                    try:
                        body = self._body_json()
                    except (ValueError, UnicodeDecodeError):
                        return self._json(400, {"error": "bad request"})
                    r = srv.pair(str(body.get("code", "")), str(body.get("name", "")),
                                 str(body.get("platform", "")))
                    if r is None:
                        return self._json(403, {"error": "bad code"})
                    if "error" in r:
                        return self._json(429, r)
                    return self._json(200, r)
                dev = self._device()
                if not dev:
                    self.close_connection = True
                    return self._json(401, {"error": "unpaired"})
                if path == "/api/upload":
                    return self._upload(dev)
                if path == "/api/upload/check":
                    try:
                        keys = [str(k) for k in self._body_json(1 << 20).get("keys", [])][:5000]
                    except (ValueError, UnicodeDecodeError):
                        return self._json(400, {"error": "bad request"})
                    return self._json(200, {"done": [k for k in keys if k in srv.uploads["done"]]})
                if path == "/api/control":  # fallback when WebSocket is blocked
                    try:
                        msg = self._body_json()
                    except (ValueError, UnicodeDecodeError):
                        return self._json(400, {"error": "bad request"})
                    return self._json(200, srv._dispatch(dev, msg, None) or {"ok": True})
                return self._json(404, {"error": "not found"})

            def _upload(self, dev: dict):
                """Resumable: X-Key names the upload, X-Offset says where this body starts, X-Total is the
                full size. A cut connection keeps the .part file; the phone asks GET /api/upload?key= and
                continues from there."""
                if not srv.host.allowed("files"):
                    self.close_connection = True
                    return self._json(403, {"error": "denied"})
                try:
                    length = int(self.headers.get("Content-Length") or -1)
                    offset = int(self.headers.get("X-Offset") or 0)
                    total = int(self.headers.get("X-Total") or (offset + length))
                except ValueError:
                    length = -1
                if length < 0 or offset < 0 or total < offset + length:
                    self.close_connection = True
                    return self._json(400, {"error": "bad length"})
                key = self.headers.get("X-Key") or secrets.token_hex(12)
                if not KEY_RE.match(key):
                    self.close_connection = True
                    return self._json(400, {"error": "bad key"})
                name = safe_name(urllib.parse.unquote(self.headers.get("X-Name") or "dosya"))
                backup = (self.headers.get("X-Folder") or "") == "backup"
                with srv._lock:
                    if key in srv.uploads["done"]:
                        self.close_connection = True
                        return self._json(200, {"ok": True, "name": srv.uploads["done"][key], "already": True})
                    meta = srv.uploads["partial"].get(key)
                    part_dir = os.path.join(srv.host.incoming_dir(), ".bridgely-partial")
                    os.makedirs(part_dir, exist_ok=True)
                    part = os.path.join(part_dir, key + ".part")
                    have = os.path.getsize(part) if (meta and os.path.exists(part)) else 0
                    if not meta or not os.path.exists(part):
                        meta = {"name": name, "total": total, "backup": backup, "started": time.time()}
                        srv.uploads["partial"][key] = meta
                        open(part, "wb").close()
                        have = 0
                if offset != have:
                    self.close_connection = True
                    return self._json(409, {"error": "offset", "offset": have})
                tr = {"id": self.headers.get("X-Upload-Id") or key, "dir": "in", "name": meta["name"], "size": total,
                      "done": offset, "state": "active", "device": dev.get("name"), "device_id": dev.get("id"),
                      "path": "", "started": time.time()}
                srv.host.transfer(dict(tr))
                last = 0.0
                left = length
                try:
                    with open(part, "ab") as f:
                        while left > 0:
                            chunk = self.rfile.read(min(CHUNK, left))
                            if not chunk:
                                break
                            f.write(chunk)
                            left -= len(chunk)
                            tr["done"] = offset + length - left
                            now = time.time()
                            if now - last > 0.1:
                                last = now
                                srv.host.transfer(dict(tr))
                except OSError:
                    pass
                if left > 0:  # cut off: keep the part for a resume
                    srv.save_uploads()
                    tr["state"] = "paused"
                    srv.host.transfer(dict(tr))
                    self.close_connection = True
                    return
                if tr["done"] < total:
                    srv.save_uploads()
                    srv.host.transfer(dict(tr))
                    return self._json(200, {"ok": True, "offset": tr["done"], "partial": True})
                folder = srv.host.backup_dir() if meta.get("backup") else srv.host.incoming_dir()
                os.makedirs(folder, exist_ok=True)
                with srv._lock:
                    final = unique_path(folder, meta["name"])
                    os.replace(part, final)
                    srv.uploads["partial"].pop(key, None)
                    srv.uploads["done"][key] = os.path.basename(final)
                    if len(srv.uploads["done"]) > 50000:
                        for k in list(srv.uploads["done"])[:10000]:
                            srv.uploads["done"].pop(k, None)
                srv.save_uploads()
                tr.update(state="done", name=os.path.basename(final), path=final, done=total)
                srv.host.transfer(dict(tr))
                return self._json(200, {"ok": True, "name": tr["name"]})

            def _stream(self, quality: int, width: int, mon: int, fps: int):
                """Live screen as MJPEG: one long response, a new JPEG every frame."""
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Connection", "close")
                self.end_headers()
                self.close_connection = True
                gap = 1.0 / fps
                try:
                    while not srv._stop.is_set():
                        t0 = time.time()
                        img = srv.host.screenshot(quality, width, mon)
                        if img:
                            self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                             + str(len(img)).encode() + b"\r\n\r\n" + img + b"\r\n")
                            self.wfile.flush()
                        time.sleep(max(0.01, gap - (time.time() - t0)))
                except OSError:
                    pass

            def _fs_resolve(self, p: str):
                root_id, _, rel = (p or "").strip("/").partition("/")
                roots = {r[0]: r for r in srv.host.fs_roots()}
                if root_id not in roots:
                    return None, None
                base = os.path.realpath(roots[root_id][2])
                target = os.path.realpath(os.path.join(base, rel)) if rel else base
                if target != base and not target.startswith(base.rstrip(os.sep) + os.sep):
                    return None, None
                return roots[root_id], target

            def _fs(self, path: str):
                q = self._query()
                p = q.get("p", "")
                if path == "/api/fs" and not p:
                    return self._json(200, {"roots": [{"id": r[0], "name": r[1]} for r in srv.host.fs_roots()
                                                      if os.path.isdir(r[2])]})
                root, target = self._fs_resolve(p)
                if not target or not os.path.exists(target):
                    return self._json(404, {"error": "not found"})
                if path == "/api/fs":
                    if not os.path.isdir(target):
                        return self._json(400, {"error": "not a folder"})
                    items = []
                    try:
                        with os.scandir(target) as it:
                            for e in it:
                                if e.name.startswith(".") or e.name.lower() in HIDDEN:
                                    continue
                                try:
                                    st = e.stat()
                                    is_dir = e.is_dir()
                                except OSError:
                                    continue
                                items.append({"name": e.name, "dir": is_dir, "size": 0 if is_dir else st.st_size,
                                              "mtime": st.st_mtime})
                                if len(items) >= 3000:
                                    break
                    except OSError:
                        return self._json(403, {"error": "no access"})
                    items.sort(key=lambda i: (not i["dir"], i["name"].lower()))
                    return self._json(200, {"path": p.strip("/"), "root": root[1], "items": items})
                if not os.path.isfile(target):
                    return self._json(400, {"error": "not a file"})
                if path == "/api/fs/thumb":
                    img = srv.host.thumbnail(target, 220)
                    if not img:
                        return self._json(404, {"error": "no preview"})
                    return self._send(200, img, "image/jpeg", {"Cache-Control": "max-age=3600"})
                if path == "/api/fs/get":
                    return self._send_file(target, os.path.basename(target), dev=self._device())
                return self._json(404, {"error": "not found"})

            def _send_file(self, file_path: str, name: str, dev: dict | None):
                size = os.path.getsize(file_path)
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(size))
                self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{urllib.parse.quote(name)}")
                self.end_headers()
                if self.command == "HEAD":
                    return
                tr = {"id": secrets.token_hex(6), "dir": "out", "name": name, "size": size, "done": 0,
                      "state": "active", "device": (dev or {}).get("name"), "device_id": (dev or {}).get("id"),
                      "path": file_path, "started": time.time()}
                srv.host.transfer(dict(tr))
                last = 0.0
                try:
                    with open(file_path, "rb") as f:
                        while True:
                            chunk = f.read(CHUNK)
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            tr["done"] += len(chunk)
                            now = time.time()
                            if now - last > 0.1:
                                last = now
                                srv.host.transfer(dict(tr))
                    tr["state"] = "done"
                except OSError:
                    tr["state"] = "failed"
                    self.close_connection = True
                srv.host.transfer(dict(tr))

            def _download(self, item_id: str, dev: dict):
                item = next((o for o in srv.outbox if o["id"] == item_id), None)
                if not item or not os.path.isfile(item["path"]):
                    return self._json(404, {"error": "gone"})
                return self._send_file(item["path"], item["name"], dev)

            def _websocket(self):
                dev = self._device()
                key = self.headers.get("Sec-WebSocket-Key")
                if "websocket" not in (self.headers.get("Upgrade") or "").lower() or not key:
                    return self._json(400, {"error": "websocket only"})
                if not dev:
                    return self._json(401, {"error": "unpaired"})
                accept = base64.b64encode(hashlib.sha1((key + WS_GUID).encode()).digest()).decode()
                self.send_response(101, "Switching Protocols")
                self.send_header("Upgrade", "websocket")
                self.send_header("Connection", "Upgrade")
                self.send_header("Sec-WebSocket-Accept", accept)
                self.end_headers()
                self.wfile.flush()
                self.close_connection = True
                sock = self.connection
                sock.settimeout(75)
                try:
                    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                except OSError:
                    pass
                client = Client(sock, dev)
                with srv._lock:
                    srv.clients.append(client)
                srv.host.device_event("online", dev)
                client.send(srv.hello(dev))
                try:
                    while client.alive and not srv._stop.is_set():
                        op, data = read_frame(self.rfile)
                        if op == 0x8:
                            client.send_frame(0x8, b"")
                            break
                        if op == 0x9:
                            client.send_frame(0xA, data)
                            continue
                        if op != 0x1:
                            continue
                        if srv.device_for_id(dev.get("id")) is None:
                            break
                        try:
                            msg = json.loads(data.decode("utf-8"))
                        except (ValueError, UnicodeDecodeError):
                            continue
                        if not isinstance(msg, dict):
                            continue
                        dev["seen"] = time.time()
                        reply = srv._dispatch(dev, msg, client)
                        if reply:
                            if "id" in msg:
                                reply["re"] = msg["id"]
                            client.send(reply)
                except (ConnectionError, OSError, socket.timeout):
                    pass
                finally:
                    client.alive = False
                    with srv._lock:
                        if client in srv.clients:
                            srv.clients.remove(client)
                    if dev.get("id") not in srv.online_ids():
                        srv.host.device_event("offline", dev)
                        srv.host.devices_changed(srv.devices)

        return Handler

    def upload_status(self, key: str) -> dict:
        if key in self.uploads["done"]:
            return {"done": True, "name": self.uploads["done"][key], "offset": 0}
        meta = self.uploads["partial"].get(key)
        if not meta:
            return {"done": False, "offset": 0}
        part = os.path.join(self.host.incoming_dir(), ".bridgely-partial", key + ".part")
        return {"done": False, "offset": os.path.getsize(part) if os.path.exists(part) else 0}

    def save_uploads(self) -> None:
        if not self.state_path:
            return
        try:
            with self._lock:
                data = json.dumps(self.uploads)
            tmp = self.state_path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(data)
            os.replace(tmp, self.state_path)
        except OSError:
            pass

    def device_for_id(self, dev_id: str | None) -> dict | None:
        return next((d for d in self.devices.values() if d.get("id") == dev_id), None)

    def _dispatch(self, dev: dict, msg: dict, client: Client | None) -> dict | None:
        t = msg.get("t")
        if t == "ping":
            return {"t": "pong", "ts": msg.get("ts")}
        if t == "sub" and client is not None:
            client.subs = {s for s in msg.get("topics", []) if isinstance(s, str)}
            if "stats" in client.subs and self.host.allowed("stats"):
                try:
                    return {"t": "stats", **self.host.stats()}
                except Exception:
                    return None
            return None
        if t == "outbox":
            return {"t": "outbox", "items": self.public_outbox()}
        if t == "forget":  # the phone unpaired itself
            threading.Thread(target=self.remove_device, args=(dev.get("id"),), daemon=True).start()
            return {"t": "ack", "ok": True}
        try:
            return self.host.handle(dev, msg)
        except Exception as exc:  # a bad message must never kill the channel
            return {"t": "error", "error": str(exc)[:200]}
