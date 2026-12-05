"""SER-8: answer_file on valid UTF-8 text over 64 KiB, with the cut on and inside a character."""

import os
import sys

UNIT = os.environ["UNIT"]
sys.path[:0] = [UNIT]

from flywheel_api.exchange import MAX_TEXT, answer_file  # noqa: E402

CASES = {
    "'é' * 40000 (the cut at 65,536 bytes falls between two characters)": "é" * 40000,
    "'a' + 'é' * 40000 (the cut falls inside an 'é')": "a" + "é" * 40000,
    "'語' * 30000 (the cut falls inside a CJK character)": "語" * 30000,
    "'a' + '語' * 30000 (the cut falls between two CJK characters)": "a" + "語" * 30000,
    "'a' + 'é' * 30000 (60,001 bytes, under the limit, the control)": "a" + "é" * 30000,
}
print(f"MAX_TEXT = {MAX_TEXT} bytes")
for label, text in CASES.items():
    data = text.encode()
    data.decode("utf-8")  # the whole file is valid UTF-8
    result = answer_file("output/answer.md", data)
    shown = None if result["text"] is None else f"{len(result['text'])} characters"
    print(f"{label}\n  {len(data)} bytes of valid UTF-8 -> size={result['size']} text={shown} truncated={result['truncated']}")
