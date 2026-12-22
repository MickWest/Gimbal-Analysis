"""Measure the two comparison images or check the bundled samples from Claims/."""
import argparse
import csv
from hashlib import sha256
import io
from pathlib import Path


def table(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue().encode("ascii")


def profile(png):
    """Record the row averages used to locate the stripe and the two arms."""
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(io.BytesIO(png)).convert("RGB"), dtype=float)
    if im.shape != (1164, 2048, 3):
        raise ValueError("Expected a 2048 by 1164 still")
    red = (im[100:180,120:1950,0]-im[100:180,120:1950,1]).mean(axis=1)
    luma = im[115:165] @ np.array([.299,.587,.114])
    arms = [luma[:,844+side*np.arange(69,143)].mean(axis=1) for side in (-1,1)]
    return table([("row", "red_minus_green", "left_luma", "right_luma")] +
                 [(y, float(red[y-100]), *(float(a[y-115]) if 115 <= y < 165 else "" for a in arms))
                  for y in range(100,180)])


def chart(png):
    """Preserve the weights and first moments before interpolation or axis calibration."""
    import cv2 as cv
    import numpy as np
    img = cv.imdecode(np.frombuffer(png, np.uint8), cv.IMREAD_COLOR)
    if img is None or img.shape != (1170,1820,3):
        raise ValueError("Expected an 1820 by 1170 chart")
    rows = [("panel", "curve", "x", "weight", "weighted_row_sum")]
    for index,(top,bottom) in enumerate(((101,569),(624,1093))):
        block = img[top:bottom,196:1641].astype(float)
        for color,channel in (("blue",0),("red",2)):
            contrast = block[:,:,channel] - np.max(np.delete(block,channel,axis=2),axis=2)
            contrast[contrast < 55] = 0
            weights = contrast.sum(axis=0)
            moments = (contrast * np.arange(top,bottom)[:,None]).sum(axis=0)
            rows.extend((index,color,x,int(w),int(m)) for x,(w,m) in enumerate(zip(weights,moments),196))
    return table(rows)


def peaks():
    with Path("data/stripe-rows.csv").open() as src:
        rows = list(csv.DictReader(src))
    if [int(r["row"]) for r in rows] != list(range(100,180)):
        raise ValueError("Unexpected row sequence")
    red = [float(r["red_minus_green"]) for r in rows]
    cutoff = .8 * max(red)
    stripe = sum(i*v for i,v in enumerate(red,100) if v>cutoff) / sum(v for v in red if v>cutoff)
    arms = [int(max(rows[15:65],key=lambda r:float(r[side]))["row"]) for side in ("left_luma","right_luma")]
    return stripe, arms


def tracks(panel, color):
    with Path("data/chart-columns.csv").open() as src:
        points = [(int(r["x"]),int(r["weight"]),int(r["weighted_row_sum"]))
                  for r in csv.DictReader(src) if r["panel"]==str(panel) and r["curve"]==color]
    if [x for x,_,_ in points] != list(range(196,1641)):
        raise ValueError("Unexpected chart column sequence")
    return [(x,m/w) for x,w,m in points if w > 50]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--still", type=Path, help="Optional frame 900 still")
    parser.add_argument("--graph", type=Path, help="Optional two-panel graph")
    args = parser.parse_args()
    for path, sample, measure in ((args.still,"stripe-rows.csv",profile),(args.graph,"chart-columns.csv",chart)):
        if path is not None:
            original = path.read_bytes()
            print("Input SHA-256", sha256(original).hexdigest())
            if measure(original) != (Path("data")/sample).read_bytes():
                raise SystemExit("Image samples differ from "+sample)
            print("MATCH", sample)
    stripe, arms = peaks()
    print("Stripe row",round(stripe,2),"arm rows",arms)
    if round(stripe,2) != 146.06 or arms != [132,133]:
        raise SystemExit("Unexpected positions")
    for panel in (0,1):
        for color in ("blue","red"):
            points = tracks(panel,color)
            if len(points)<2 or max(b[0]-a[0] for a,b in zip(points,points[1:]))>=10:
                raise SystemExit("Gap in chart samples")
            print("Panel",panel,color,len(points),"measured columns")


if __name__ == "__main__":
    main()
