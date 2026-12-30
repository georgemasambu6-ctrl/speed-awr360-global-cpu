import os, json, hashlib, secrets
from datetime import datetime, timezone, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import psycopg2
from psycopg2.extras import RealDictCursor
from hakiki_ai import hakiki_tawala, hakiki_check, hakiki_status

DATABASE_URL = os.environ.get("DATABASE_URL", "")
PAYMENT_URL = "https://speed-awr360-global-cpu.onrender.com"
ADMIN_SECRET = os.environ.get("SPEED_ADMIN_SECRET", "") or os.environ.get("ADMIN_SECRET", "")

def db():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def rekodi(aina, nani, maelezo, pesa=0, sarafu="TZS"):
    try:
        with db() as conn:
            with conn.cursor() as c:
                c.execute("INSERT INTO hakiki_events(aina,nani,maelezo,pesa,sarafu,created_at) VALUES(%s,%s,%s,%s,%s,%s)",
                          (aina, nani or "Mgeni", maelezo, pesa or 0, sarafu or "TZS", now().isoformat()))
    except Exception as e:
        print("HAKIKI rekodi error:", e, flush=True)

def init_db():
    with db() as conn:
        with conn.cursor() as c:
            c.execute("""
            CREATE TABLE IF NOT EXISTS users(
                id SERIAL PRIMARY KEY,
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
                id SERIAL PRIMARY KEY,
                device_id TEXT, amount_tzs INTEGER, months INTEGER,
                reference TEXT UNIQUE, paid_at TEXT, expires_at TEXT,
                currency TEXT DEFAULT 'TZS', amount_original NUMERIC DEFAULT 0,
                payer_type TEXT, payer_name TEXT, representative TEXT, payer_reg TEXT
            );
            CREATE TABLE IF NOT EXISTS hakiki_events(
                id SERIAL PRIMARY KEY,
                aina TEXT, nani TEXT, maelezo TEXT,
                pesa NUMERIC DEFAULT 0, sarafu TEXT DEFAULT 'TZS',
                created_at TEXT
            );
            """)
            for col, typ in [("currency","TEXT DEFAULT 'TZS'"),("amount_original","NUMERIC DEFAULT 0"),
                             ("payer_type","TEXT"),("payer_name","TEXT"),("representative","TEXT"),("payer_reg","TEXT")]:
                c.execute(f"ALTER TABLE payments ADD COLUMN IF NOT EXISTS {col} {typ}")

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
        body = json.dumps(data, default=str).encode()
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
        if self.path == "/api/hakiki/status":
            return self.send_json(200, hakiki_status())
        if self.path == "/api/health":
            return self.send_json(200, {"ok": True, "app": "SPEED AWR360 GLOBAL CPU", "hakiki_ai": True})
        if self.path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        data = self.read_json()

        if self.path == "/api/hakiki/check":
            return self.send_json(200, hakiki_check(data))

        # HAKIKI AI ya Gemini inatawala vipengele vyote
        hakiki_matokeo = hakiki_tawala(self.path, data)
        if hakiki_matokeo:
            rekodi("INFO", data.get("email") or data.get("device_id"),
                   f"HAKIKI AI GEMINI - {self.path} - {json.dumps(hakiki_matokeo, default=str)[:500]}")

        if self.path == "/api/auth/register":
            if not all(data.get(k) for k in ("name", "email", "phone", "password")):
                return self.send_json(400, {"message": "Jaza taarifa zote"})
            approved = 0 if data.get("accountType") == "special-free" else 1
            try:
                with db() as conn:
                    with conn.cursor() as c:
                        c.execute("INSERT INTO users(name,email,phone,password_hash,account_type,approved) VALUES(%s,%s,%s,%s,%s,%s)",
                                  (data["name"], data["email"], data["phone"], hash_password(data["password"]), data.get("accountType"), approved))
            except psycopg2.IntegrityError:
                rekodi("INFO", data.get("email"), "USAJILI UMESHINDWA - Email au simu tayari imesajiliwa")
                return self.send_json(400, {"message": "Email au simu tayari imesajiliwa"})
            rekodi("INFO", data["name"], f"USAJILI MPYA - Jina: {data['name']} - Email: {data['email']} - Simu: {data['phone']} - Aina: {data.get('accountType')}")
            return self.send_json(200, {"ok": True})

        if self.path == "/api/auth/login":
            ident = data.get("emailOrPhone") or ""
            with db() as conn:
                with conn.cursor() as c:
                    c.execute("SELECT * FROM users WHERE email=%s OR phone=%s", (ident, ident))
                    user = c.fetchone()
            if not user or not check_password(data.get("password") or "", user["password_hash"]):
                rekodi("INFO", ident, "LOGIN IMESHINDWA - Email/simu au password si sahihi")
                return self.send_json(401, {"message": "Email/simu au password si sahihi"})
            if not user["approved"]:
                rekodi("INFO", user["email"], "LOGIN IMEKATALIWA - Akaunti bado haijaidhinishwa")
                return self.send_json(403, {"message": "Akaunti yako inasubiri kuidhinishwa"})
            token = secrets.token_hex(32)
            with db() as conn:
                with conn.cursor() as c:
                    c.execute("INSERT INTO sessions(token_hash,email,created_at) VALUES(%s,%s,%s)",
                              (hashlib.sha256(token.encode()).hexdigest(), user["email"], now().isoformat()))
            rekodi("INFO", user["name"], f"LOGIN IMEFANIKIWA - Email: {user['email']}")
            return self.send_json(200, {"token": token, "name": user["name"]})

        if self.path == "/api/auth/logout":
            rekodi("INFO", data.get("email"), "LOGOUT - Mtumiaji ametoka")
            return self.send_json(200, {"ok": True})

        if self.path == "/api/detection/verify":
            device_id = str(data.get("device_id") or "").strip()
            if not device_id:
                return self.send_json(400, {"status": "UNVERIFIED", "message": "Device_id inahitajika"})
            os_name = str(data.get("detection") or (data.get("os") or ""))
            with db() as conn:
                with conn.cursor() as c:
                    c.execute("""INSERT INTO devices(device_id,last_seen,os) VALUES(%s,%s,%s)
                                 ON CONFLICT(device_id) DO UPDATE SET last_seen=EXCLUDED.last_seen, os=EXCLUDED.os""",
                              (device_id, now().isoformat(), os_name))
                    c.execute("SELECT * FROM devices WHERE device_id=%s", (device_id,))
                    row = c.fetchone()
            status, expires_at = row["status"], row["expires_at"]
            if status == "PAID" and expires_at and datetime.fromisoformat(expires_at) <= now():
                status = "EXPIRED"
                with db() as conn:
                    with conn.cursor() as c:
                        c.execute("UPDATE devices SET status='EXPIRED' WHERE device_id=%s", (device_id,))
            rekodi("INFO", device_id, f"HAKIKI DEVICE - Status: {status} - OS: {os_name}")
            return self.send_json(200, {"status": status, "device_id": device_id,
                                        "expires_at": expires_at, "payment_url": PAYMENT_URL, "hakiki_ai": hakiki_matokeo})

        if self.path == "/api/admin/payment/confirm":
            if not ADMIN_SECRET or self.headers.get("X-Admin-Secret") != ADMIN_SECRET:
                rekodi("INFO", "Mgeni", "HACKER ALIJARIBU ADMIN - Admin secret si sahihi - AMEKATALIWA")
                return self.send_json(401, {"message": "Unauthorized"})
            device_id = str(data.get("device_id") or "").strip()
            months = int(data.get("months") or 0)
            amount_tzs = int(data.get("amount_tzs") or data.get("amount_tzs_equivalent") or 0)
            currency = str(data.get("currency") or "TZS").strip().upper()
            amount_original = data.get("amount") or amount_tzs
            reference = str(data.get("reference") or "").strip()
            if not device_id or months not in (1, 3, 6, 12) or amount_tzs != months * 20000 or not reference:
                rekodi("INFO", device_id, f"MALIPO YAMEKATALIWA - Thamani si sahihi - {amount_original} {currency} = TZS {amount_tzs} - Miezi: {months} - Ref: {reference}")
                return self.send_json(400, {"message": "Taarifa za malipo si sahihi. Thamani lazima iwe sawa na TSh 20,000 kwa mwezi, kwa pesa yoyote."})
            with db() as conn:
                with conn.cursor() as c:
                    c.execute("SELECT expires_at FROM devices WHERE device_id=%s", (device_id,))
                    row = c.fetchone()
            base = now()
            if row and row["expires_at"] and datetime.fromisoformat(row["expires_at"]) > base:
                base = datetime.fromisoformat(row["expires_at"])
            expires_at = (base + timedelta(days=30 * months)).isoformat()
            try:
                with db() as conn:
                    with conn.cursor() as c:
                        c.execute("""INSERT INTO payments(device_id,amount_tzs,months,reference,paid_at,expires_at,currency,amount_original,payer_type,payer_name,representative,payer_reg)
                                     VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                                  (device_id, amount_tzs, months, reference, now().isoformat(), expires_at,
                                   currency, amount_original, data.get("payer_type"), data.get("payer_name"),
                                   data.get("representative"), data.get("payer_reg")))
                        c.execute("""INSERT INTO devices(device_id,status,expires_at) VALUES(%s,'PAID',%s)
                                     ON CONFLICT(device_id) DO UPDATE SET status='PAID', expires_at=EXCLUDED.expires_at""",
                                  (device_id, expires_at))
            except psycopg2.IntegrityError:
                rekodi("INFO", device_id, f"MALIPO YAMEKATALIWA - Reference hii tayari imetumika: {reference}")
                return self.send_json(400, {"message": "Reference hii tayari imetumika"})
            rekodi("IN", data.get("payer_name") or device_id,
                   f"MALIPO YAMETHIBITISHWA - {amount_original} {currency} = TZS {amount_tzs} - Miezi: {months} - Lipa Namba 10055686 - Ref: {reference} - Device: {device_id} - IMETUNZWA",
                   amount_tzs, "TZS")
            return self.send_json(200, {"ok": True, "status": "PAID", "device_id": device_id, "expires_at": expires_at, "hakiki_ai": hakiki_matokeo})

        if self.path in ("/api/refund", "/api/send-money"):
            rekodi("INFO", data.get("email"), "ALITAKA KURUDISHIWA/KUTUMIWA PESA - HAKIKI AI IMEKATA - MFUMO NI KUTUNZA TU")
            return self.send_json(403, {"message": "Mfumo hauruhusu kurudisha wala kutuma pesa. Ni kutunza tu."})

        if self.path == "/api/hakiki/message":
            rekodi("INFO", data.get("email"), f"UJUMBE - {data.get('message','')} - HAKIKI AI imejibu automatic")
            return self.send_json(200, {"ok": True, "reply": "Ujumbe wako umepokelewa na HAKIKI AI.", "hakiki_ai": hakiki_matokeo})

        return self.send_json(404, {"message": "Not found"})

init_db()
port = int(os.environ.get("PORT", "10000"))
print(f"Running on port {port}", flush=True)
ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
# Praise And Glory To God, Amen
