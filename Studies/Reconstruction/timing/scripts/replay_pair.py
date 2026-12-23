"""Optional 6 NM check. Executes a verified copy of the authors' code with three changed settings."""

import argparse
import csv
import hashlib
import os
from pathlib import Path
import runpy
import tempfile
import warnings


import model


def replay(inputs):
    """Keep the authors' files intact and the figures in a temporary folder."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for key, expected in model.INPUTS.items():
            data = (inputs / key).read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f"Wrong SHA-256 for {key}")
            if key == model.PROGRAM:
                for old, new in [
                    (b"Wind_direction=-35", b"Wind_direction=-26"),
                    (b"offset=15", b"offset=0"),
                    (b"dist_init=8.", b"dist_init=6."),
                ]:
                    if data.count(old) != 1:
                        raise ValueError("Parameter assignment changed")
                    data = data.replace(old, new)
            (folder / key).write_bytes(data)
        (folder / "Figures").mkdir()
        os.environ.update(MPLBACKEND="Agg", MPLCONFIGDIR=tmp, XDG_CACHE_HOME=tmp)
        here = Path.cwd()
        try:
            os.chdir(tmp)
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="FigureCanvasAgg is non-interactive")
                state = runpy.run_path(model.PROGRAM)
            if state["revf"] != 731:
                raise ValueError("Unexpected endpoint of first reversed interval")
            records = model.calculate(state)[2:]
        finally:
            os.chdir(here)
    timing = Path(__file__).resolve().parents[1]
    with (timing / "results/paired/examples.csv").open() as stream:
        saved = [r for r in csv.DictReader(stream) if r["example"] == "paired_search"]
    if len(records) != 102 or len(saved) != 102:
        raise ValueError("Expected 102 target velocities")
    for k in ["ground_kt", "air_kt", "ground_along_kt", "air_along_kt", "vertical_kt", "midpoint"]:
        diff = max(abs(a[k] - float(b[k])) for a, b in zip(records, saved))
        print(k, "max abs difference against angular replay", diff)
        if diff >= 1.0e-6:
            raise ValueError(f"Mismatch in {k}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inputs", type=Path, required=True, help="Folder containing the authors’ two pinned files"
    )
    replay(parser.parse_args().inputs.resolve())
