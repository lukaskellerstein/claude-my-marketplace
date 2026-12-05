import os, re, subprocess, sys
R, T = sys.argv[1], sys.argv[2]
D = R + "/evidence/defects"
env = dict(os.environ, PYTHONPATH=f"{R}/clean/libs/common:{R}/clean/services/school", TEST_PG_PORT="56877", PYTHONDONTWRITEBYTECODE="1")
why = {
1:"Wrong: the restore command crashes on the make-up booking's foreign key, so the closed month is not put back and the family journalled as erased keeps its contacts.",
2:"Wrong: enrolled in week 5 without starts_on, the student starts on the term's first day, joins 5 past lessons and enrolment_changed says k = n = 10 (the whole term).",
3:"Wrong: a family with an active enrolment and 12 future lessons had its names and contacts erased, because left_on was never cleared.",
4:"Wrong: only the time changed, yet the parent's in-time excuse, the excused mark and the make-up right vanished.",
5:"Wrong: ending the enrolment, recording that the family left and changing the time all fail with 409 once a make-up is booked.",
6:"Wrong: after one cancelled lesson was moved, neither the group time nor a closed day on the new date can be saved.",
7:"Wrong: make-up lessons are offered and booked (HTTP 201) on days entered as holidays, and stay planned.",
8:"Wrong: the make-up lesson is gone but its booking stays 'booked' with no lesson, so the parent cannot book again (already_used)."}
for i, line in why.items():
    cmd = [f"{T}/venv/bin/python", "-m", "pytest", f"{D}/helper/test_repro.py", "-k", f"ser{i}", "-p", "no:cacheprovider", f"--rootdir={D}/helper", "-s", "-q", "-W", "ignore", "-p", "no:logging"]
    out = subprocess.run(cmd, cwd=f"{R}/clean/services/school", env=env, capture_output=True, text=True)
    text = out.stdout + out.stderr
    kept = []
    for l in text.splitlines():
        l = re.sub(r"20\d\d-\d\d-\d\d [\d:,]+ INFO .*", "", l)
        if l.strip(" ."):
            kept.append(l[:600])
    head = (f"Command (in {R}/clean/services/school; throw-away PostgreSQL: docker run -e POSTGRES_PASSWORD=test -p 127.0.0.1:56877:5432 postgres:18-alpine;\n"
            f"venv = locked dependencies from uv export, outside the tree):\nPYTHONPATH={env['PYTHONPATH']} TEST_PG_PORT=56877 " + " ".join(cmd))
    open(f"{D}/SER-{i}.txt", "w").write(head + "\n\nOutput:\n" + "\n".join(kept) + "\n\n" + line + "\n")
    print(i, len(kept), kept[-1])
