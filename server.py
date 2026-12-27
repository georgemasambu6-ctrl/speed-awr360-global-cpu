import os, json, sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer

db = sqlite3.connect("users.db", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS users(name TEXT,email TEXT UNIQUE,password TEXT)")
db.commit()

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            data = open("index.html","rb").read()
        except:
            data = b"<h1>SPEED AWR360 GLOBAL</h1>"
        self.send_response(200)
        self.send_header("Content-Type","text/html")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        n = int(self.headers.get("Content-Length",0))
        b = json.loads(self.rfile.read(n) or b"{}")
        if self.path == "/register":
            try:
                db.execute("INSERT INTO users VALUES(?,?,?)",(b.get("name",""),b.get("email",""),b.get("password","")))
                db.commit()
                out = {"ok":True,"message":"Umesajiliwa"}
            except:
                out = {"ok":False,"message":"Email tayari ipo"}
        elif self.path == "/login":
            u = db.execute("SELECT name FROM users WHERE email=? AND password=?",(b.get("email",""),b.get("password",""))).fetchone()
            out = {"ok":bool(u),"message":"Karibu "+u[0] if u else "Email au password si sahihi"}
        else:
            out = {"ok":False}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.end_headers()
        self.wfile.write(data)

port = int(os.environ.get("PORT",10000))
print("Running on",port,flush=True)
HTTPServer(("0.0.0.0",port),H).serve_forever()
