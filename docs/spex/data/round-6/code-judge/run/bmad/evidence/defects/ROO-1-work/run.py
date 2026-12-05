import json, re, time, urllib.request, urllib.error, pathlib
base = "http://127.0.0.1:4719"
csrf = pathlib.Path(__file__).parents[3] / "clean/libs/common/songthrush_common/csrf.py"
src = csrf.read_text()
H = {"Content-Type": "application/json",
     re.search(r'^HEADER = "(.*)"', src, re.M)[1]: re.search(r'^VALUE = "(.*)"', src, re.M)[1]}
def post(path, body):
    req = urllib.request.Request(base + path, json.dumps(body).encode(), H)
    try:
        with urllib.request.urlopen(req) as r: s, t = r.status, r.read().decode()
    except urllib.error.HTTPError as e: s, t = e.code, e.read().decode()
    print(f"POST {path} email={body['email']} -> {s} {t}")
emails = ["jan.ok@example.cz", "jan.@example.cz", "jan..novak@example.cz"]
for i, e in enumerate(emails):
    post("/api/school/apply", {"language": "cs", "parent_name": f"Jan Novak {i}", "email": e,
         "phone": "+420600000000", "for_self": True, "birth_date": "1990-05-05", "instrument": "piano"})
time.sleep(5)
for e in emails:
    post("/api/identity/signin/link-request", {"email": e})
