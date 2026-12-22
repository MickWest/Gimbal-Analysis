"""Compare the default regeneration with the distributed tables."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(a, b, where="summary"):
    if type(a) is not type(b):
        raise ValueError(where)
    if isinstance(a, dict) and a.keys() == b.keys():
        for key in a:
            check(a[key], b[key], where+"."+key)
    elif isinstance(a, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            check(x, y, f"{where}[{i}]")
    elif isinstance(a, float) and math.isclose(a, b, abs_tol=1e-9, rel_tol=0):
        return
    elif a != b:
        raise ValueError(where)


if __name__ == "__main__":
    ref, run = ROOT/"results", ROOT/"out"
    if (ref/"axis.csv").read_bytes() != (run/"axis.csv").read_bytes():
        raise ValueError("Frame table differs")
    check(json.loads((ref/"summary.json").read_text()), json.loads((run/"summary.json").read_text()))
    print("All frame rows, summary fields and hashes agree.")
