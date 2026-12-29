import os, json, hashlib, secrets
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
users = []
tokens = {}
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
        return json.loads(self.rfile.read(length) or b"{}")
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
            if any(u["email"] == data["email"] or u["phone"] == data["phone"] for u in users):
                return self.send_json(400, {"message": "Email au simu tayari imesajiliwa"})
            data["passwordHash"] = hashlib.sha256(data.pop("password").encode()).hexdigest()
            data["approved"] = data.get("accountType") != "special-free"
            users.append(data)
            return self.send_json(200, {"ok": True})
        if self.path == "/api/auth/login":
            pw = hashlib.sha256((data.get("password") or "").encode()).hexdigest()
            user = next((u for u in users if u["email"] == data.get("emailOrPhone") or u["phone"] == data.get("emailOrPhone")), None)
            if not user or user["passwordHash"] != pw:
                return self.send_json(401, {"message": "Email/simu au password si sahihi"})
            if not user["approved"]:
                return self.send_json(403, {"message": "Akaunti yako inasubiri kuidhinishwa"})
            token = secrets.token_hex(32)
            tokens[token] = user["email"]
            return self.send_json(200, {"token": token, "name": user["name"]})
        return self.send_json(404, {"message": "Not found"})
port = int(os.environ.get("PORT", "10000"))
print("Running on port", port, flush=True)
ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
# Praise And Glory To God, Amen
