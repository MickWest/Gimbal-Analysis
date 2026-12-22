"""Show two individual cloud crops, with and without pointers, in out/."""

import subprocess
from hashlib import sha256
from importlib.util import find_spec
from pathlib import Path

import numpy as np
from extract import DIGEST, FFMPEG, ROOT, VIDEO
from PIL import Image, ImageDraw, ImageFont

# Zero-based positions inside the crop. Each row marks a band chosen by eye.
EXAMPLES = {
    50: ("dark", [(51, 39), (82, 43), (119, 59)], [(173, 62), (219, 76), (257, 91)]),
    500: ("bright", [(32, 20), (61, 38), (88, 48)], [(139, 30), (162, 44), (185, 53)]),
}
CROP = np.s_[282:390, 125:446]
BG, WHITE, LIGHT = "#0c1622", "#f6f9fd", "#b6ccdf"
GOLD, CYAN = "#ffd259", "#5eebe0"
FONTS = Path(find_spec("matplotlib").origin).parent / "mpl-data/fonts/ttf"


def decode_examples():
    if sha256(VIDEO.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong WMV. See PROVENANCE.md.")
    select = "+".join(f"eq(n,{i})" for i in EXAMPLES)
    command = [
        *FFMPEG,
        "-nostdin",
        "-v",
        "error",
        "-i",
        str(VIDEO),
        "-map",
        "0:v:0",
        "-vf",
        f"select='{select}'",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    data = subprocess.check_output(command)
    return np.frombuffer(data, np.uint8).reshape(len(EXAMPLES), 480, 640, 3)


def label(draw, x, y, text, size=28, secondary=False, anchor="lm"):
    name = "DejaVuSans.ttf" if secondary else "DejaVuSans-Bold.ttf"
    font = ImageFont.truetype(str(FONTS / name), size)
    draw.text((x, y), text, LIGHT if secondary else WHITE, font, anchor=anchor)


def arrow(draw, x, y, color):
    # Stop short of the indicated pixel so it stays completely visible.
    x, y = 40 + 4 * x + 2, 650 + 4 * y + 2
    for width, ink in [(8, BG), (4, color)]:
        draw.line((x + 24, y - 57, x + 5, y - 12), ink, width)
    draw.polygon([(x + 4, y - 9), (x + 2, y - 31), (x + 21, y - 23)], color)


def detail(frame, number, title, out):
    kind, first, second = EXAMPLES[number]
    crop = frame[CROP]
    zoom = np.repeat(np.repeat(crop, 4, axis=0), 4, axis=1)
    panel = Image.new("RGB", (1364, 1168), BG)
    draw = ImageDraw.Draw(panel)
    label(draw, 40, 47, f"GIMBAL    /    {title}", 30)
    label(draw, 1324, 47, "4× zoom    ·    original contrast", 27, True, "rm")
    label(draw, 40, 100, "Original pixels")
    label(draw, 40, 617, f"Same pixels with pointers to {kind} bands")
    for y in (134, 650):
        panel.paste(Image.fromarray(zoom), (40, y))
    for group, color in [(first, GOLD), (second, CYAN)]:
        for x, y in group:
            arrow(draw, x, y, color)
    note = "Each 4 × 4 block is one decoded pixel. No smoothing, rotation or frame averaging."
    label(draw, 40, 1125, note, 26, True)
    path = out / f"cloud-{number}.png"
    panel.save(path)

    saved = np.asarray(Image.open(path))
    np.testing.assert_array_equal(saved[134:566, 40:1324], zoom)
    for x, y in first + second:
        i, j = 650 + 4 * y, 40 + 4 * x
        np.testing.assert_equal(
            saved[i : i + 4, j : j + 4], np.tile(crop[y, x], (4, 4, 1))
        )
        # Sanity check the local contrast against patches above and below.
        above, center, below = [
            np.median(crop[r - 2 : r + 3, x - 2 : x + 3]) for r in (y - 11, y, y + 11)
        ]
        dark = center < min(above, below)
        bright = center > max(above, below)
        if not (dark if kind == "dark" else bright):
            raise ValueError(f"Unexpected contrast at frame {number}, crop ({x}, {y})")


def run(out=ROOT / "out"):
    out.mkdir(exist_ok=True)
    panel = Image.new("RGB", (1364, 684), BG)
    draw = ImageDraw.Draw(panel)
    label(draw, 28, 45, "GIMBAL    /    Cloud measurement window", 32)
    label(draw, 1336, 45, "321 × 108 pixels", 28, True, "rm")
    for k, (number, frame) in enumerate(zip(EXAMPLES, decode_examples())):
        title = f"Frame {number}    ·    {number * 1001 / 30000:.2f} s"
        detail(frame, number, title, out)
        x, y = 28 + k * 668, 135
        label(draw, x, y - 31, title, 25)
        panel.paste(Image.fromarray(frame), (x, y))
        # The inner edge of the outline abuts the crop without covering it.
        draw.rectangle((x + 122, y + 279, x + 448, y + 392), outline=GOLD, width=3)
        shown = np.asarray(panel)[y : y + 480, x : x + 640]
        np.testing.assert_array_equal(shown[CROP], frame[CROP])
    note = (
        "Source pixels    x = 125–445    ·    y = 282–389    ·    zero-based, inclusive"
    )
    label(draw, 28, 649, note, 25, True)
    panel.save(out / "cloud-window.png")


if __name__ == "__main__":
    run()
