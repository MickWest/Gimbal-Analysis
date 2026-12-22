"""Restore allow-listed survey records from the five publication archives."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]/'results/survey'
def main():
    records=json.loads((ROOT/'RecordManifest.json').read_text())['files']
    for archive in sorted({r['archive']for r in records}):
        selected={r['path']:r for r in records if r['archive']==archive}
        with zipfile.ZipFile(ROOT/archive)as z:
            if set(z.namelist())!=set(selected):raise ValueError('Archive member mismatch')
            for name,r in selected.items():
                rel=Path(name)
                if rel.is_absolute()or'..'in rel.parts or rel.parts[0]!='cells':raise ValueError('Invalid record path')
                b=z.read(name)
                if hashlib.sha256(b).hexdigest()!=r['sha256']:raise ValueError('Record hash mismatch')
                dest=ROOT/rel;dest.parent.mkdir(parents=True,exist_ok=True)
                if dest.exists()and dest.read_bytes()!=b:raise ValueError('Different existing record: '+name)
                dest.write_bytes(b)
    print(f'Verified and restored {len(records)} records; no fitting performed.')
if __name__=='__main__':main()
