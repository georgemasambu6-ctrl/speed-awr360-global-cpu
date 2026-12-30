import os, json, urllib.request

KEY = os.environ.get("GEMINI_API_KEY", "")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
FICHA = {"password", "token", "secret", "api_key"}

def safisha(d):
    if isinstance(d, dict):
        return {k: safisha(v) for k, v in d.items() if k.lower() not in FICHA}
    if isinstance(d, list):
        return [safisha(x) for x in d]
    return d

def gemini(prompt):
    if not KEY:
        return {"ok": False, "error": "GEMINI_API_KEY haipo Render"}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}"
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    return {"ok": True, "result": json.loads(text)}

def hakiki_check(data):
    try:
        return gemini("Wewe ni HAKIKI AI. Hakiki data hii, tambua makosa au "
            'taarifa zinazokosekana. Jibu JSON: {"sahihi": true, "sababu": "...", "marekebisho": "..."}\n'
            + json.dumps(safisha(data))[:4000])
    except Exception as e:
        return {"ok": False, "error": str(e)}

def hakiki_tawala(path, data):
    # Gemini inahakiki kila kipengele, isipokuwa login/register
    if path in ("/api/auth/login", "/api/auth/register", "/api/hakiki/check"):
        return None
    return hakiki_check({"endpoint": path, "data": data})

def hakiki_status():
    return {"hakiki_ai": "Gemini", "model": MODEL, "key_ipo": bool(KEY)}
