"""Extract the three optional measurement frames from your own copy of the video."""
from hashlib import file_digest
from pathlib import Path
import subprocess

source = Path("local/Marik1080.mp4")
with source.open("rb") as stream:
    if file_digest(stream, "sha256").hexdigest() != "716a7ce739baac2c4309336388dc938f2d293add3727cdeca44eb8a63ec98816":
        raise ValueError("Check local/Marik1080.mp4 against source/inputs.sha256")
folder = Path("local/stills")
folder.mkdir(exist_ok=True)
for second in (565, 901, 936):
    target = folder / f"{second}.png"
    if not target.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-n", "-ss", str(second), "-i", str(source),
                        "-map", "0:v:0", "-frames:v", "1", str(target)], check=True)
for row in Path("source/slide-inputs.sha256").read_text().splitlines():
    digest, path = row.split("  ", 1)
    with Path(path).open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError("Check the decoder, input and extracted frame " + path)
print("Verified three measurement frames in local/stills/")
