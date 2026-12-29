import os, json, hashlib, secrets, sqlite3
from datetime import datetime, timezone, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

DB_PATH = os.environ.get("DATABASE_PATH", "speed_awr360.db")
PAYMENT_URL = "https://speed-awr360-global-cpu.onrender.com"
ADMIN_SECRET = os.environ.get("SPEED_ADMIN_SECRET", "")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, email TEXT UNIQUE, phone TEXT UNIQUE,
            password_hash TEXT, account_type TEXT, approved INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS sessions(
            token_hash TEXT PRIMARY KEY, email TEXT, created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS devices(
            device_id TEXT PRIMARY KEY, status TEXT DEFAULT 'UNPAID',
            expires_at TEXT, last_seen TEXT, os TEXT
        );
        CREATE TABLE IF NOT EXISTS payments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT, amount_tzs INTEGER, months INTEGER,
            reference TEXT UNIQUE, paid_at TEXT, expires_at TEXT
        );
        """)

def now():
    return datetime.now(timezone.utc)

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()
    return f"{salt}${digest}"

def check_password(password, stored):
    try:
        salt, _ = stored.split("$", 1)
        return secrets.compare_digest(hash_password(password, salt), stored)
    except Exception:
        return False

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory="customer", **kw)

    def send_json(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            return json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return {}

    def do_GET(self):
        if self.path == "/api/health":
            return self.send_json(200, {"ok": True, "app": "SPEED AWR360 GLOBAL CPU"})
        if self.path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        data = self.read_json()

        if self.path == "/api/auth/register":
            if not all(data.get(k) for k in ("name", "email", "phone", "password")):
                return self.send_json(400, {"message": "Jaza taarifa zote"})
            approved = 0 if data.get("accountType") == "special-free" else 1
            try:
                with db() as c:
                    c.execute(
                        "INSERT INTO users(name,email,phone,password_hash,account_type,approved) VALUES(?,?,?,?,?,?)",
                        (data["name"], data["email"], data["phone"],
                         hash_password(data["password"]), data.get("accountType"), approved),
                    )
            except sqlite3.IntegrityError:
                return self.send_json(400, {"message": "Email au simu tayari imesajiliwa"})
            return self.send_json(200, {"ok": True})

        if self.path == "/api/auth/login":
            ident = data.get("emailOrPhone") or ""
            with db() as c:
                user = c.execute("SELECT * FROM users WHERE email=? OR phone=?", (ident, ident)).fetchone()
            if not user or not check_password(data.get("password") or "", user["password_hash"]):
                return self.send_json(401, {"message": "Email/simu au password si sahihi"})
            if not user["approved"]:
                return self.send_json(403, {"message": "Akaunti yako inasubiri kuidhinishwa"})
            token = secrets.token_hex(32)
            with db() as c:
                c.execute("INSERT INTO sessions(token_hash,email,created_at) VALUES(?,?,?)",
                          (hashlib.sha256(token.encode()).hexdigest(), user["email"], now().isoformat()))
            return self.send_json(200, {"token": token, "name": user["name"]})

        if self.path == "/api/detection/verify":
            device_id = str(data.get("device_id") or "").strip()
            if not device_id:
                return self.send_json(400, {"status": "UNVERIFIED", "message": "device_id inahitajika"})
            os_name = str((data.get("detection") or {}).get("os") or "")
            with db() as c:
                c.execute(
                    "INSERT INTO devices(device_id,last_seen,os) VALUES(?,?,?) "
                    "ON CONFLICT(device_id) DO UPDATE SET last_seen=excluded.last_seen, os=excluded.os",
                    (device_id, now().isoformat(), os_name),
                )
                row = c.execute("SELECT * FROM devices WHERE device_id=?", (device_id,)).fetchone()
            status, expires_at = row["status"], row["expires_at"]
            if status == "PAID" and expires_at and datetime.fromisoformat(expires_at) <= now():
                status = "EXPIRED"
                with db() as c:
                    c.execute("UPDATE devices SET status='EXPIRED' WHERE device_id=?", (device_id,))
            return self.send_json(200, {
                "status": status, "device_id": device_id,
                "expires_at": expires_at, "payment_url": PAYMENT_URL,
            })

        if self.path == "/api/admin/payment/confirm":
            if not ADMIN_SECRET or self.headers.get("X-Admin-Secret") != ADMIN_SECRET:
                return self.send_json(401, {"message": "Unauthorized"})
            device_id = str(data.get("device_id") or "").strip()
            months = int(data.get("months") or 0)
            amount = int(data.get("amount_tzs") or 0)
            reference = str(data.get("reference") or "").strip()
            if not device_id or months not in (1, 3, 6, 9, 12) or amount != months * 20000 or not reference:
                return self.send_json(400, {"message": "Taarifa za malipo si sahihi"})
            with db() as c:
                row = c.execute("SELECT expires_at FROM devices WHERE device_id=?", (device_id,)).fetchone()
                base = now()
                if row and row["expires_at"] and datetime.fromisoformat(row["expires_at"]) > base:
                    base = datetime.fromisoformat(row["expires_at"])
                expires_at = (base + timedelta(days=30 * months)).isoformat()
                try:
                    c.execute(
                        "INSERT INTO payments(device_id,amount_tzs,months,reference,paid_at,expires_at) VALUES(?,?,?,?,?,?)",
                        (device_id, amount, months, reference, now().isoformat(), expires_at),
                    )
                except sqlite3.IntegrityError:
                    return self.send_json(400, {"message": "Reference hii tayari imetumika"})
                c.execute(
                    "INSERT INTO devices(device_id,status,expires_at) VALUES(?,'PAID',?) "
                    "ON CONFLICT(device_id) DO UPDATE SET status='PAID', expires_at=excluded.expires_at",
                    (device_id, expires_at),
                )
            return self.send_json(200, {"ok": True, "status": "PAID", "device_id": device_id, "expires_at": expires_at})

        return self.send_json(404, {"message": "Not found"})

init_db()
port = int(os.environ.get("PORT", "10000"))
print("Running on port", port, flush=True)
ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
# Praise And Glory To God, Amen
