"""Render a cloud-registered replay and a patch-locked control from local/GIMBAL.wmv."""
import csv
import subprocess as sp
import sys
from pathlib import Path
from functools import lru_cache

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from redline import center, decode, out, start, stop

W, H = 1440, 936
bg, panel, ink, muted = "#0b1620", "#132636", "#f4f8fc", "#acc1cf"
red, blue, gold = "#ff7877", "#62e3ff", "#f9d582"
first, last = 750, 970
frames = decode()
with open(out/"red-native.csv") as f:
    rows = {int(r["wmv_zero"]): {k: float(v) for k,v in r.items() if k!="method"}
            for r in csv.DictReader(f) if r["method"]=="projected"}
base = rows[start]


@lru_cache(None)
def font(sz, bold):
    name = "Arial" + (" Bold" if bold else "") + ".ttf"
    p = Path("/System/Library/Fonts/Supplemental")/name
    return ImageFont.truetype(str(p) if p.exists() else "DejaVuSans"+("-Bold" if bold else "")+".ttf",sz)


def put(x,y,txt,size=22,color=ink,bold=False,anchor="lm"):
    draw.text((x,y),txt,font=font(size,bold),fill=color,anchor=anchor)


def paste(i,canvas,scale,origin):
    r = rows[i]
    m = cv.getRotationMatrix2D(tuple(center),r["roll_ccw"],scale)
    m[:,2] += np.array(origin) - center + scale*np.array([r["center_x"],-r["center_up"]])
    # Exclude the peripheral labels and black padding in each tile.
    m[:,2] += m[:,:2] @ [148,67]
    cv.warpAffine(frames[i,67:404,148:464],m,canvas.shape[::-1],dst=canvas,borderMode=cv.BORDER_TRANSPARENT)


def delta(i,key):
    return rows[i][key]-base[key]


def guides(box,arm_y,patch_y,ax,px,scale):
    left,top,right,bottom=box
    for y,mid,radius,colour in [(arm_y,ax,87,red),(patch_y,px,19,blue)]:
        y=top+round(y)
        for a,b in [(left,min(right,left+mid-radius*scale)),(max(left,left+mid+radius*scale),right)]:
            if b>a:
                draw.line((a,y,b,y),colour,2)
        # Transparent reference over the features, so they remain visible.
        a,b=max(left,left+mid-radius*scale),min(right,left+mid+radius*scale)
        if b>a:
            draw.line((a,y,b,y),colour+"65",2)


# Stationary tiles show the spatial reference, the current frame is always painted last.
wide=np.full((324,1360),30,np.uint8)
scale=1.52
origin=(680+scale*3940,57+scale*base["arms_up"])
for i in range(710,1016,24):
    paste(i,wide,scale,origin)
wide=(wide*.58).astype(np.uint8)
movie=sp.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
    "-s",f"{W}x{H}","-r","15000/1001","-i","-","-an","-c:v","libx264","-threads","3",
    "-crf","16","-pix_fmt","yuv420p","-movflags","+faststart",str(out/"RedLine.mp4")],stdin=sp.PIPE)
for i in range(first,last+1):
    r=rows[i]
    page=Image.new("RGB",(W,H),bg)
    draw=ImageDraw.Draw(page,"RGBA")
    put(40,39,"GIMBAL    /    Do the horizon arms follow the patch?",34,ink,True)
    put(1400,39,f"WMV  {i}     {r['seconds']:.2f} s     Half speed",23,muted,False,"rm")
    put(40,91,"01    Aligned on clouds",24,ink,True)
    put(347,91,"Dim tiles stay fixed. The bright tile is the current frame.",21,muted)
    put(1400,91,"Both guides fixed at frame 867",21,muted,False,"rm")
    pano=wide.copy()
    paste(i,pano,scale,origin)
    page.paste(Image.fromarray(pano),(40,118))
    guides((40,118,1399,442),57,57+scale*base["gap"],origin[0]+scale*r["arms_x"],
           origin[0]+scale*r["patch_x"],scale)
    put(40,482,"02    Hold the patch still",24,ink,True)
    put(640,482,"03    Rise since frame 867",24,ink,True)
    put(1400,482,"Native pixels",21,muted,False,"rm")
    lock=np.full((310,556),30,np.uint8)
    z=2.84
    paste(i,lock,z,(371-z*r["patch_x"],217+z*r["patch_up"]))
    page.paste(Image.fromarray(lock),(40,512))
    guides((40,512,595,822),217-z*base["gap"],217,371+z*(r["arms_x"]-r["patch_x"]),371,z)
    put(40,854,"Change in vertical gap",22,muted)
    put(596,854,f"{delta(i,'gap'):+.2f} px",25,gold,True,"rm")
    draw.rectangle((640,512,1399,822),panel)
    def gx(j):return round(700+670*(j-first)/(last-first))
    def gy(v):return round(697-17*v)
    draw.rectangle((gx(start),539,gx(stop),787),"#253e4a")
    put((gx(start)+gx(stop))//2,536,"Long turn",19,gold,True,"mm")
    for v in (-4,-2,0,2,4,6,8):
        draw.line((696,gy(v),1374,gy(v)),"#68808e" if v==0 else "#354b5a")
        put(682,gy(v),str(v),17,muted,False,"rm")
    for j in (750,800,850,867,900,924,950,970):
        put(gx(j),800,str(j),16,gold if j in (start,stop) else muted,False,"mm")
    draw.line((gx(i),555,gx(i),780),ink,2)
    for k,color in [("arms_up",red),("patch_up",blue)]:
        draw.line([(gx(j),gy(delta(j,k))) for j in range(first,last+1)],color,3)
        x,y=gx(i),gy(delta(i,k))
        draw.ellipse((x-6,y-6,x+6,y+6),color,ink,2)
    put(652,854,f"Horizon arms   {delta(i,'arms_up'):+.2f} px",23,red,True)
    put(1388,854,f"Dark patch   {delta(i,'patch_up'):+.2f} px",23,blue,True,"rm")
    put(40,905,"Source   GIMBAL.wmv   /   Projected leveling   /   Zero-based frames   /   Shading marks 10–90% of the third image rotation.",20,muted)
    if i==stop:
        page.save(out/"RedLine.png")
    movie.stdin.write(page.tobytes())
movie.stdin.close()
assert movie.wait()==0
if "--wmv-only" in sys.argv:
    sys.exit(0)

# Write optional crops to out/ for local comparison with the measurements.
with open(out/"red-edit.csv") as f:
    edited={int(r["edit_zero"]):r for r in csv.DictReader(f)}
v=cv.VideoCapture("local/Marik-red-line.mp4")
for i in range(238):
    ok,f=v.read()
    if i in (65,162,185,220,237):
        x = round(float(edited[i]["patch_x"]))
        crop = f[281:395,x-114:x+86]
        cv.imwrite(str(out/f"red-{i}.png"),crop)
v.release()
