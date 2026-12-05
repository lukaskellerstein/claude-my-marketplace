"""FLY-7: a judge that abstained is reported as ERROR in failures.md."""

import fly_common  # noqa: F401  sets sys.path
import conftest
from flywheel_loop import report

ABSTAINED = {"value": None, "error": None, "rationale": "No article applies to this ticket, so there is nothing to cite."}
BELOW_TOP = {"value": 0.5, "error": None, "rationale": "missing fact of t1"}
evaluation = {
    "tasks": [{"id": "t1", "reward": 0.5, "judges": {"kb_citation": ABSTAINED, "must_mention": BELOW_TOP}}],
    "judges": [{"name": "kb_citation", "mean": None, "pass_rate": None}, {"name": "must_mention", "mean": 0.5}],
}

print(f"the abstained verdict: {ABSTAINED}")
print(f"report.failed(abstained verdict, None) = {report.failed(ABSTAINED, None)}  (the code's own rule: None and no error is an abstention, not a failure)")
text = report.failures(conftest.version(), evaluation, {"t1": "Run oc patch."}, 0)
print("--- failures.md, as report.failures builds it")
print(text, end="")
print("--- end")
line = next(line for line in text.splitlines() if line.startswith("- kb_citation"))
print(f"\nRESULT: the abstained judge's line is {line!r}")
