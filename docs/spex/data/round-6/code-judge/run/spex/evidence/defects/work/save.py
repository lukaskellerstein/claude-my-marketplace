import subprocess, sys, os
from pathlib import Path
work = Path(__file__).resolve().parent
py = work.parents[2] / "clean/backend/.venv/bin/python"
why = {
 "ROO-1": ("test_roo1", "WRONG: on the day of the decline the hourly retention.purge deleted the family and application (FAMILY_DELETED published, reopen gives 404), though the data is to be kept one year after the last application."),
 "ROO-2": ("test_roo2", "WRONG: the cancelled term 1 lesson is recorded as money back, but it is on no invoice (term 2 was sent before term 1 ended, sending again adds none) and billing lists nothing to pay by bank."),
 "ROO-3": ("test_roo3", "WRONG: a lesson marked attended became cancelled_teacher, and cancellation email and text were queued for a lesson that was given."),
 "ROO-4": ("test_roo4", "WRONG: today's already held, unmarked lesson was deleted (weekday change) or handed to the new teacher (teacher change); the teacher who held it gets 404."),
 "ROO-5": ("test_roo5", "WRONG: the new group student has an unmarked row on a cancelled lesson, so closing September is refused as unmarked, and that parent got no cancellation email."),
}
for ident, (test, line) in why.items():
    cmd = [str(py), "-m", "pytest", "-p", "no:cacheprovider", "--rootdir", ".", "-c", "/dev/null",
           "--timeout=120", "-s", "-q", "-W", "ignore", "test_roo.py", "-k", test]
    out = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                         env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}).stdout
    shown = f"cd {work} && PYTHONDONTWRITEBYTECODE=1 " + " ".join(cmd)
    (work.parent / f"{ident}.txt").write_text(f"$ {shown}\n(script: work/test_roo.py)\n\n{out}\n{line}\n")
    print(ident, out.strip().splitlines()[-1])
