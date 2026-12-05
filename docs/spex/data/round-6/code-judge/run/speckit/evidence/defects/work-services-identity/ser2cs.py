import json, re, sys, time, glob, os, urllib.request, http.cookiejar
BASE = "http://127.0.0.1:4781/api"
OUTBOX = sys.argv[1]
PASSWORD = sys.argv[2]
EMAIL = None

def client():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

def call(c, method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "X-Requested-With": "test"})
    with c.open(req, timeout=30) as r:
        return json.loads(r.read() or b"null")

def mails():
    return {p for p in glob.glob(OUTBOX + "/**/*", recursive=True) if os.path.isfile(p)}

def new_link(c):
    before = mails()
    call(c, "POST", "/identity/sign-in/link", {"email": EMAIL})  # no language given
    for _ in range(60):
        time.sleep(1)
        for p in mails() - before:
            text = open(p, encoding="utf-8").read()
            if EMAIL in text and "token=" in text:
                return text
    raise SystemExit("no mail")

office = client()
call(office, "POST", "/identity/sign-in/password", {"email": "office1b@x.test" if False else "office1@sample.example.test", "password": PASSWORD})
fam = next(f for f in call(office, "GET", "/school/families") if f["language"] == "cs" and f["students"])
EMAIL = fam["contacts"][0]["email"]
print("family contact:", EMAIL)

print("1. school family language:", fam["language"])

parent = client()
mail = new_link(parent)
token = re.search(r"token=([A-Za-z0-9_-]+)", mail).group(1)
me = call(parent, "POST", "/identity/sign-in/link/use", {"token": token})
print("2. parent signed in, account language:", me["language"])
print("3. PATCH /identity/me {language: en} ->", call(parent, "PATCH", "/identity/me", {"language": "en"})["language"])
time.sleep(5)
print("   GET /identity/me 5 s later:", call(parent, "GET", "/identity/me")["language"])
print("   school family language:", call(office, "GET", f"/school/families/{fam['id']}")["language"])

s = fam["students"][0]
call(office, "PUT", f"/school/students/{s['id']}",
     {"name": s["name"], "birth_date": s["birth_date"], "plays": "edited by the office"})
print("4. office edited only the 'plays' note of a student (PUT /school/students/<id>)")
for i in range(30):
    time.sleep(1)
    lang = call(parent, "GET", "/identity/me")["language"]
    if lang != "en":
        break
print(f"5. parent GET /identity/me after {i+1} s:", lang)
mail = new_link(client())
print("6. next sign-in link mail (no language in the request):")
print("\n".join("   " + l for l in re.sub(r"token=[A-Za-z0-9_-]+", "token=<redacted>", mail).splitlines()))
