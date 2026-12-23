"""Check the local Gimbal edition. Python 3.11, standard library, no network."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

import ReaderLinks
import media

ROOT = Path(__file__).resolve().parents[1]
INDEX = "Files.sha256"


def check(ok, error):
    if not ok:
        raise ValueError(error)


def read_file(root, name):
    path = root/name
    check(not Path(name).is_absolute() and path.resolve()==path and path.is_relative_to(root)
          and ".git" not in path.parts, "Invalid path "+name)
    check(path.is_file(), "Missing file "+name)
    return path.read_bytes()


def export(root):
    files = {INDEX: read_file(root, INDEX)}
    for row in files[INDEX].decode().splitlines():
        expected, name = row.split("  ", 1)
        check(name not in files, "Repeated file "+name)
        data = read_file(root, name)
        check(sha256(data).hexdigest() == expected, "Changed file "+name)
        files[name] = data
    return files


def claims(files):
    folder = "Claims/data/controller/"
    check({name[len(folder):] for name in files if name.startswith(folder)} ==
          {"checks.json", "fit_late.json", "gofast_windows.json"}, "Unexpected controller data")
    # The search reader creates these fragment targets at runtime.
    reader = files["Claims/Reader.html"].decode()
    rows,_ = json.JSONDecoder().raw_decode(reader.split("const rows=",1)[1])
    source = list(csv.DictReader(io.StringIO(files["Claims/source/claims.psv"].decode()), delimiter="|"))
    check(not any(f.startswith(("Claims/source/stills/", "Claims/source/supplements/")) or f in
                  {"Claims/Transcript.md", "Claims/source/Marik.srt", "Claims/source/description.txt",
                   "Claims/source/ZaineOffset.png"} for f in files), "Unexpected presentation material")
    check(len({t for row in rows for t in row["stills"]}) == 69, "Expected 69 slide times")
    check(re.findall(r'<a id="q(\d+)"></a>', files["Claims/Passages.md"].decode()) ==
          list(map(str,range(1,516))), "Check passage anchors")
    ids = [r["id"] for r in rows]
    by_id={s["id"]:s for s in source}
    check(len(ids)==len(set(ids))==len(source)==94 and set(ids)==set(by_id), "Claim index differs")
    check(Counter(key[:1] for key in ids)=={"C":65, "V":19, "E":9, "D":1},
          "Presentation entry types differ")
    fields = {"id", "claim", "cues", "stills", "test", "check"}
    anchors = re.findall(r"^### ([A-Z]\d+[a-z]?)$", files["Claims/Claims.md"].decode(), re.M)
    check(anchors == ids, "Reader and text index order differ")
    for r in rows:
        s=by_id[r["id"]]
        check(set(s)==fields and set(r)==fields | {"chapter", "parts"}, "Check fields at "+r["id"])
        check(all(r[k]==s[k] for k in ("claim", "cues", "test")), "Reader wording differs at "+r["id"])
        check(r["stills"]==list(map(int,s["stills"].split())), "Reader slide times differ at "+r["id"])
        check([part["cues"] for part in r["parts"]]==s["cues"].split(), "Reader cues differ at "+r["id"])
        check(f'id="refs-{r["test"]}"' in reader, "Missing data links for "+r["id"])
        check(all(set(part)=={"cues","first","start","stop"} for part in r["parts"]),
              "Unexpected passage fields at "+r["id"])
    return set(ids)


def links(files):
    copy = files.copy()
    del copy["Claims/scripts/viewer.html"]  # Raw template used to generate Reader.html.
    ids = claims(files)
    check(all(re.fullmatch("[A-Z][0-9]+[a-z]?", s) for s in ids),"Unexpected claim identifier")
    copy["Claims/Reader.html"] += "".join(f'<a id="{s}"></a>' for s in ids).encode()
    urls = ReaderLinks.check("Gimbal-Analysis", copy, {"Gimbal-Analysis", "Open-Source-Analysis", "Gimbal-IB6830-Attenuation"})
    for url in urls:
        path = urlsplit(url).path
        if "/blob/" in path or "/tree/" in path:
            check(re.search(r"/(?:blob|tree)/[a-f0-9]{40}(?:/|$)",path), "Mutable external evidence "+url)
    return len(ids)


def evidence(files):
    studies = json.loads(files["studies.json"])
    tables = json.loads(files["Claims/data/replication.json"])
    for study, row in studies.items():
        for name, expected in row["evidence"].items():
            path = row["directory"]+"/"+name
            check(sha256(files[path]).hexdigest()==expected,"Evidence mismatch at "+path)
        if study=="Gimbal-IB6830-Attenuation":
            check(row["commit"] is None or re.fullmatch("[a-f0-9]{40}",row["commit"]),
                  "Check the IB6830 source")
    check(len(tables)==7,"Unexpected replication table count")
    for name, info in tables.items():
        check(sha256(files["Claims/data/"+name]).hexdigest()==info["sha256"], "Replication table changed "+name)
    shared = json.loads(files["Shared.json"])
    for paths in shared:
        check(len(paths)>1 and all(files[name]==files[paths[0]] for name in paths[1:]), "Inconsistent copies "+repr(paths))
    check(any({"Claims/data/axis.csv","Studies/Rotation/results/axis.csv","Studies/Reconstruction/data/axis.csv"} <= set(p) for p in shared),
          "Missing common rotation measurement")
    return len(shared)


def verify(root=ROOT, full=False, recompute=False):
    files=export(root)
    groups=evidence(files)
    ids=links(files)
    entries=media.load(root)
    missing=media.process(root, entries)
    print(f"Verified {len(files)-1} files, {groups} sets of shared inputs and {ids} presentation entries. "
          f"Checked reader links and {len(entries)} media records. {missing} files stored separately.")
    if full:
        check(not missing, "Restore videos and archives first. See Verification.md")
    if full or recompute:
        for directory, command in [("Studies/Reconstruction","compare"), ("Claims","test"),("Claims","build")]:
            extra=["--full"] if full and command=="compare" else []
            subprocess.run([sys.executable,"-B",f"scripts/{command}.py",*extra],cwd=root/directory,check=True)
            # Compare against the original bytes, even if the script also replaced the manifest.
            for name, original in files.items():
                check(read_file(root, name)==original, f"{directory}/scripts/{command}.py changed {name}")
        rec=root/"Studies/Reconstruction"
        for name in ["pairs.csv","comparison.json"]:
            check((rec/"out"/name).read_bytes()==(rec/"results"/name).read_bytes(),name+" changed")
        print("Survey comparison, claim calculations and reader checks passed. Listed files unchanged.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--recompute",action="store_true",help="Recompute the saved comparisons from the included data")
    p.add_argument("--full",action="store_true",help="Also check restored assets and recompute saved comparisons in out/")
    try:
        args=p.parse_args()
        verify(full=args.full,recompute=args.recompute)
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Check failed: {exc}")
