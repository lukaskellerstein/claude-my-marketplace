"""FLY-8, the precondition: the flywheel API's import check takes an eval.yaml with a judge named score."""

import sys

sys.dont_write_bytecode = True
from flywheel_api import usecase

EVAL = "name: support\njudges:\n  - name: score\n    description: Overall quality\n    score_range: [0, 1]\n"
for files in ({"eval.yaml": EVAL.encode()}, {"eval.yaml": EVAL}):
    problems = []
    try:
        data = usecase._read_eval(files, problems)
    except Exception as exc:  # the other form of Files
        print(f"({type(files['eval.yaml']).__name__} content: {type(exc).__name__}: {exc})")
        continue
    print(f"usecase._read_eval on an eval.yaml with `- name: score`: problems={problems}, judges={data and data['judges']}")
    break
