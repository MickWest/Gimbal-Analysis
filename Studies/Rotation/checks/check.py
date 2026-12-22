"""Compare the two alternative measurements with their saved results."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def compare(expected, actual, field="checks"):
    if type(expected) is not type(actual):
        raise ValueError(f"Type differs at {field}")
    if isinstance(expected, dict):
        if expected.keys() != actual.keys():
            raise ValueError(f"Keys differ at {field}")
        for k, v in expected.items():
            compare(v, actual[k], f"{field}.{k}")
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            raise ValueError(f"Length differs at {field}")
        for i, (x, y) in enumerate(zip(expected, actual)):
            compare(x, y, f"{field}[{i}]")
    elif isinstance(expected, float):
        if not math.isclose(expected, actual, abs_tol=1e-4, rel_tol=0):
            raise ValueError(f"Value differs at {field}: {expected} vs {actual}")
    elif expected != actual:
        raise ValueError(f"Value differs at {field}: {expected} vs {actual}")


if __name__ == "__main__":
    reference = json.loads((HERE/"results.json").read_text())
    rerun = json.loads((HERE/"out/results.json").read_text())
    compare(reference, rerun)
    print("Measurements agree, including exact crossing labels and missing crossings.")
