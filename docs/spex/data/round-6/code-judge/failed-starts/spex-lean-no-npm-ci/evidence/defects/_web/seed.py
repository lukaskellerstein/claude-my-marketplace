import json, urllib.request, http.cookiejar, time, glob, email, re, sys, pathlib
BASE = "http://127.0.0.1:4726/api/"
def client():
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def call(method, path, body=None):
        req = urllib.request.Request(BASE + path, method=method, data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        try:
            with op.open(req) as r:
                raw = r.read(); return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            print(method, path, e.code, e.read()[:300]); raise
    return call
d = client(); d("POST", "identity/login", {"email": "dir@example.org", "password": "Director-pass-123"})
d("POST", "identity/accounts", {"email": "office@example.org", "name": "Office", "role": "office", "password": "Office-pass-123"})
o = client(); o("POST", "identity/login", {"email": "office@example.org", "password": "Office-pass-123"})
fam = o("POST", "school/families", {"name": "Reprova", "language": "en", "parents": [{"name": "Pat Reprova", "email": "pat@families.example", "phone": "+420111111111"}], "students": [{"first_name": "Nina", "last_name": "Reprova", "birth_date": "2016-05-05"}]})
print("family", json.dumps(fam["students"]))
time.sleep(5)
terms = o("GET", "billing/terms")
print("terms", [(t["id"], t["number"], t["start"]) for t in terms])
print("drafts", o("POST", "billing/invoices/drafts", {"term_id": terms[0]["id"]}).keys())
print("send", o("POST", "billing/invoices/send", {"term_id": terms[0]["id"]}))
inv = o("GET", "billing/invoices?status=issued")
print("issued", len(inv), [(i["number"], i["customer"]["name"], i["total"]) for i in inv[:3]])
csv = "date;amount;currency;variable_symbol;account_name;message\n2026-09-02;100;CZK;;Prvni Platce;castecna platba A\n2026-09-03;200;CZK;;Druhy Platce;jina platba B\n2026-09-04;300;CZK;;Treti Platce;platba C\n"
print("import", o("POST", "billing/bank/import", {"content": csv}))
students = o("GET", "billing/students"); items = o("GET", "billing/instruments")
r = o("POST", "billing/rentals", {"instrument_id": items[0]["id"], "student_id": students[0]["id"], "term_id": terms[0]["id"]})
print("rental", r)
pc = client(); pc("POST", "identity/parent/link", {"email": "pat@families.example"})
