"""Generate the claim index and reader from source records. Python 3.11+, offline."""
import argparse
import csv
from html import escape
import io
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from ReaderLinks import web_link

FIELDS = ("id", "cues", "stills", "test", "claim", "check")
VIDEO = "https://www.youtube.com/watch?v=hk_cuDp3pY4"
# Each group links measurements and source records, with no conclusions assigned.
SOURCES = {
    "Record": ["graves-timeline.csv", "GOFAST.png", "GIMBAL.png", "../source/alignment.json"],
    "Pan": ["orientation_paths.csv", "leveled-motion.csv", "figure9.csv", "survey.csv", "streaks.csv"],
    "Track": ["model.csv", "axis.csv", "figure6-tracks.csv", "alternatives.csv", "selection.csv", "turns.csv"],
    "Geometry": ["checks.json", "windows.csv", "figure6-height.csv", "rivals.json"],
    "Axis": ["axis.csv", "edited.csv", "border.csv", "cone.csv"],
    "Size": ["shape.csv", "asymmetry.csv", "masks.csv", "gimbal_blob.csv", "size_path.csv", "selection.csv"],
    "Optics": ["axis.csv", "edited.csv", "leveled-motion.csv", "controller/checks.json"],
    "Pod": ["cone.csv", "shifts.csv", "shifts_cv.csv", "controller/checks.json", "controller/gofast_windows.json"],
    "Expert": ["../Methods.md#expert", "../Passages.md"],
    "Joint": ["checks.json", "selection.csv", "rivals.json", "replication.json"],
}
TOPICS = {
    "Record": "Accounts and records", "Pan": "Panorama", "Track": "Flight path",
    "Geometry": "Viewing geometry", "Axis": "Image rotation", "Size": "Shape and size",
    "Optics": "Optics", "Pod": "Camera system", "Expert": "Quoted correspondence",
    "Joint": "Combined claims",
}
TIMING = [
    ("Timing graph", "FrameTiming.md"),
    ("Figure 7 calculation", "../Studies/Reconstruction/README.md#1-when-does-the-turn-happen"),
    ("Image measurements", "../Studies/Rotation/README.md"),
]


# Keep these destinations in sync with the IDs discussed in Outcomes.md.
OUTCOMES = {
    **dict.fromkeys(("C27", "C38"), "Outcomes.md#reversal-and-rotation"),
    **dict.fromkeys(("C18", "C19", "C29"), "Outcomes.md#downward-pan"),
    **dict.fromkeys(("C04", "C39", "C40", "C42", "C43", "C49", "C50"), "Outcomes.md#rotating-glare"),
    "C60": "Outcomes.md",
}


def clock(t):
    return "%02d:%02d" % divmod(int(t), 60)


def passage_times(text):
    records = csv.DictReader(io.StringIO(text))
    if records.fieldnames != ["cue", "start_s", "stop_s"]:
        raise ValueError("Check the cue timing columns")
    times = {}
    for i, row in enumerate(records, 1):
        start, stop = float(row["start_s"]), float(row["stop_s"])
        if i != int(row["cue"]) or len(row) != 3 or not (0 <= start <= 1378 and start <= stop <= 1380):
            raise ValueError(f"Check the times at cue {i}")
        times[i] = (start, stop)
    if len(times) != 515:
        raise ValueError("Expected 515 presentation timings")
    return times


def rows_from(text, cues):
    source = csv.DictReader(io.StringIO(text), delimiter="|")
    if tuple(source.fieldnames) != FIELDS:
        raise ValueError("Check the claim fields")
    rows = []
    coverage = {n: [] for n in cues}
    for rec in source:
        if not re.fullmatch(r"[A-Z]\d+[a-z]?", rec["id"]) or rec["test"] not in TOPICS:
            raise ValueError(f"Check the ID and method for {rec['id']}")
        parts = []
        for label in rec["cues"].split():
            values = list(map(int, label.split("-")))
            first, last = values[0], values[-1]
            if not (1 <= first <= last <= len(cues)) or len(values) > 2:
                raise ValueError(f"Invalid cue range {label}")
            numbers = range(first, last+1)
            for n in numbers:
                coverage[n].append(rec["id"])
            parts.append(dict(cues=label, first=first, start=cues[first][0], stop=cues[last][1]))
        rows.append(dict(rec, parts=parts, stills=list(map(int, rec["stills"].split()))))
    if len(rows) != 94 or len({r["id"] for r in rows}) != 94 or not all(coverage.values()):
        raise ValueError("Check the 94 IDs and caption coverage")
    times = {t for r in rows for t in r["stills"]}
    if len(times) != 69 or min(times) < 0 or max(times) > 1378 or any(not r["stills"] for r in rows):
        raise ValueError("Check the 69 presentation slide times")
    return sorted(rows, key=lambda r: r["parts"][0]["start"]), coverage


def entry(row):
    key = row["id"]
    links = []
    for part in row["parts"]:
        time = part["start"]
        links.append(f"[Play {clock(time)}]({VIDEO}&t={int(time)}s) · "
                     f"[Cues {part['cues']}](Passages.md#q{part['first']})")
    slides = " · ".join(f"[{clock(s)}]({VIDEO}&t={s}s)" for s in row["stills"])
    methods = [("Method and data", "Methods.md#" + row["test"].lower()), ("Reader", "Reader.html#" + key)]
    if key in OUTCOMES:
        methods.insert(0, ("Discussed in Outcomes", OUTCOMES[key]))
    if key == "C38":
        methods.extend(TIMING)
    if key == "D01":
        methods.append(("Published description", VIDEO))
    points = " · ".join(f"[{label}]({url})" for label, url in methods)
    return [f"### {key}", "", f"**{row['claim']}**", "", f"**Test** · {row['check']}", "",
            " · ".join(links), "", "Slide times · " + slides, "", points, ""]


def generate(inputs):
    def read(file):
        return inputs[file].decode("utf-8")

    cues = passage_times(read("source/times.csv"))
    rows, coverage = rows_from(read("source/claims.psv"), cues)
    chapters = json.loads(read("source/chapters.json"))["chapters"]
    # The file metadata repeats 11:53. Use the 12:53 heading from the presentation.
    if float(chapters[10]["start_time"]) != 713:
        raise ValueError("Check the chapter correction")
    chapters[10].update(start_time="773", tags={"title": "Falsifying the “Rotating Glare” Theory"})

    def chapter(t):
        return max(i for i, c in enumerate(chapters) if float(c["start_time"]) <= t)

    def link(key):
        return f"[{key}](Claims.md#{key.lower()})"

    index = [
        web_link("Claims/Claims.md"), "",
        "# The 94 presentation entries in viewing order", "",
        "The 94 entries cover 65 claims, 19 slide or quotation details, 9 items of cited evidence and 1 qualification. "
        "Each of the 13 claims discussed in [Outcomes](Outcomes.md) links to its discussion. "
        "Other entries propose checks, some still to be run. "
        "See [findings](Findings.md) for measured results and [the timing test for C38](FrameTiming.md) for one example.", "",
        f"Each bold statement paraphrases material from [Marik von Rennenkampff’s presentation]({VIDEO}), "
        "its slides, quoted sources or description. Each test identifies "
        "a way to check the statement. Some tests require additional records.", "",
        "[Open the reader](Reader.html) · [Methods](Methods.md) · [Passage index](Passages.md) · "
        "[Claims table](source/claims.psv) · [Overview](README.md)", "",
        "C marks a claim, E marks cited evidence, V marks slide, quotation or credit details "
        "and D marks a qualification in the description. Links use presentation time. Slide times can differ from the narration. "
        "A repeated claim can appear in several passages.", "",
    ]
    passages = [
        web_link("Claims/Passages.md"), "",
        "# Find a passage in the presentation", "",
        f"Each time opens [the presentation]({VIDEO}) near the start of a passage. "
        "The summaries paraphrase claims. Check who is speaking and listen to the complete passage before quoting it. "
        "Excerpts of West speaking partly overlap cues 287–291 and 410–417.", "",
        "[All entries](Claims.md) · [Reader](Reader.html) · [Cue times](source/times.csv) · "
        "[Cue to claim mapping](source/coverage.csv) · [Sources](Methods.md#record)", "",
    ]
    summaries = {row["id"]: row["claim"] for row in rows}
    table = io.StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(["cue", "seconds", "chapter", "ids"])
    for i, part in enumerate(chapters):
        heading = part["tags"]["title"]
        title = f"## {clock(float(part['start_time']))} · {heading}"
        index.extend([title, ""])
        passages.extend([title, ""])
        groups = []
        seen = set()
        for n, (t, _) in cues.items():
            if chapter(t) != i:
                continue
            ids = coverage[n]
            seen.update(ids)
            writer.writerow([n, t, heading, " ".join(ids)])
            if not groups or groups[-1][-1] != ids:
                groups.append(([n], t, ids))
            else:
                groups[-1][0].append(n)
        for numbers, start, ids in groups:
            anchors = "".join(f'<a id="q{n}"></a>' for n in numbers)
            cue = f"Cue {numbers[0]}" if len(numbers) == 1 else f"Cues {numbers[0]}–{numbers[-1]}"
            passages.extend([f"{anchors}[**{clock(start)}**]({VIDEO}&t={int(start)}s) · {cue}", ""])
            passages.extend(f"- {link(k)} · {summaries[k]}" for k in dict.fromkeys(ids))
            passages.append("")
        here = [r for r in rows if chapter(r["parts"][0]["start"]) == i]
        for row in here:
            row["chapter"] = heading
            index.extend(entry(row))
        if not here:
            index.extend(["This passage reprises earlier claims. See " +
                          ", ".join(link(k) for k in coverage_order(rows, seen)) + ".", ""])

    refs = []
    for test, sources in SOURCES.items():
        urls = [s[3:] if s.startswith("../") else "data/" + s for s in sources]
        refs.append(template(test, [(Path(s).name, s) for s in urls]))
    # Text is placed in the DOM as text nodes, with links emitted separately.
    for row in rows:
        check_links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", row["check"])
        key = row["id"]
        if key in OUTCOMES:
            check_links.insert(0, ("Discussed in Outcomes", OUTCOMES[key]))
        if key == "C38":
            check_links.extend(TIMING)
        if check_links:
            refs.append(template(key, check_links))
            row["check"] = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", row["check"])
    data = json.dumps(rows, ensure_ascii=False).replace("<", r"\u003c")
    html = (read("scripts/viewer.html").replace("__REFERENCES__", "\n".join(refs))
            .replace("__TOPICS__", json.dumps(TOPICS)).replace("__ROWS__", data))
    return {"Claims.md": "\n".join(index).encode(), "Passages.md": "\n".join(passages).encode(),
            "source/coverage.csv": table.getvalue().encode(), "Reader.html": html.encode()}


def coverage_order(rows, seen):
    return [r["id"] for r in rows if r["id"] in seen]


def template(ident, links):
    body = " ".join(f'<a href="{escape(path)}">{escape(title)}</a>' for title, path in links)
    return f'<template id="refs-{ident}">{body}</template>'


INPUTS = ("source/times.csv", "source/claims.psv", "source/chapters.json", "scripts/viewer.html")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate the four reading files")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = generate({name: (root/name).read_bytes() for name in INPUTS})
    for name, data in output.items():
        if args.write:
            (root/name).write_bytes(data)
        elif (root/name).read_bytes() != data:
            raise SystemExit("Changed reading file " + name)
    print(f"{'Regenerated' if args.write else 'Verified'} 94 presentation entries, 515 cue timings and 69 slide times.")


if __name__ == "__main__":
    main()
