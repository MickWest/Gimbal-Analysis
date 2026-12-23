"""Render the Gimbal timing comparison with either cloud leveling rule.

From the repository root run python3 -B Claims/scripts/tilt_movie.py --render
with or without --jet-up. Requires Claims/requirements.txt and FFmpeg with
libx264. Writes to Claims/out/tilt. Without --render, save only the stills.
See Claims/Tilt.md for the assumptions behind the two traces.
"""
from pathlib import Path
from functools import lru_cache
import math
import csv
import subprocess
import argparse
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

from tilt_panorama import registrations, transform, cloud_layer, decode, SCALE, FONTS

PUB = Path(__file__).resolve().parents[2]
AVENIR = Path("/System/Library/Fonts/Avenir Next.ttc")
cv2.setNumThreads(1)

DATA = PUB/"Claims/data"
W,H = 1920,1080
RATE = 30000/1001
START,PEAK,MID,END = 132,63,156,174
HOLDS = {0:START, 320:PEAK, 600:MID, 1030:END}
OUT = PUB/"Claims/out/tilt"
BG = (10,21,34)
PANEL = (14,30,46)
TEXT = (242,248,252)
SUB = (175,196,213)
GRID = (35,55,72)
EDGE = (56,79,99)
GOLD = (255,191,84)
GHOST = (127,106,74)
BLUE = (47,111,214)
BLUE_LIGHT = (124,186,255)
GREEN = (92,229,199)
PINK = (255,131,134)
CYAN = (115,212,252)
U = np.arange(1031)
TAB = np.genfromtxt(DATA/"tilt.csv",delimiter=",",names=True)
TRACK = np.loadtxt(DATA/"figure6-tracks.csv",delimiter=",",skiprows=1)
np.testing.assert_array_equal(TAB["model_label"],TRACK[:,0])
np.testing.assert_array_equal(TAB["wmv_zero"],TRACK[:,0]-1)
np.testing.assert_array_equal(TAB["wmv_zero"],U[::10])

def interp(v,step=10):
    if v.ndim == 2:
        return np.column_stack([interp(col,step) for col in v.T])
    return np.interp(U, U[::step], v)

# Observer initially heads along positive y. The model supplies the range of
# the missing starting point, the initial azimuth is the first bearing anchor.
bearing = np.genfromtxt(PUB/"Studies/Reconstruction/timing/results/paired/inputs.csv",
                        delimiter=",",names=True)["bearing_anchor_deg"][0]
a = bearing*(3.14159/180)
sa,ca = math.sin(a),math.cos(a)
assert np.isnan(TRACK[0,4:]).all()
TRACK[0,4:6] = TAB["horizontal_nm"][0]*np.array([sa,ca])
TRACK[0,6] = float(TAB["slant_nm"][0])*math.sin(-2*3.14159/180)
plane = interp(TRACK[:,1:4])
target = interp(TRACK[:,4:7])
dist = np.linalg.norm(target-plane,axis=1)
ground = np.linalg.norm((target-plane)[:,:2],axis=1)
np.testing.assert_allclose(dist[::10],TAB["slant_nm"],atol=1e-7,rtol=0)
np.testing.assert_allclose(ground[::10],TAB["horizontal_nm"],atol=1e-7,rtol=0)
fixed = np.degrees(np.arctan2(-target[0,2],ground) - 2*3.14159/180)
np.testing.assert_allclose(fixed[::10], TAB["fixed_down"],atol=1e-7,rtol=0)
# Plan coordinates: initial sightline right, its clockwise normal down.
basis = np.array([[sa,ca],[ca,-sa]])
unit = 93.
mapzero = np.array([131.,723.])
jet = plane[:,:2] @ basis*unit + mapzero
object_xy = target[:,:2] @ basis*unit + mapzero
np.testing.assert_allclose(np.linalg.norm(object_xy-jet,axis=1)/unit,ground,atol=1e-10)
# Face along air heading rather than the track over the ground. Remove the
# assumed 120 kt wind from -35 deg. The original steps are 1/3 second apart.
wind = -120*np.array([np.sin(-35*3.14159/180),np.cos(-35*3.14159/180)])
headings = (np.diff(TRACK[:,1:3],axis=0)*10800-wind) @ basis
yaw = np.r_[math.atan2(-sa,ca),np.unwrap(np.arctan2(headings[:,1],headings[:,0]))]
yaw = interp(yaw)

@lru_cache(None)
def font(n,face=2):
    if use_avenir:
        return ImageFont.truetype(str(AVENIR),n,index=face)
    # Matplotlib includes DejaVu Sans. Scale its wider glyphs to the same layout.
    name = "DejaVuSans.ttf" if face == 5 else "DejaVuSans-Bold.ttf"
    return ImageFont.truetype(str(FONTS/name),round(n*{0:.86,2:.83,5:.91}[face]))

@lru_cache(maxsize=400)
def tile(txt,n,col,face):
    f=font(n,face)
    x0,y0,x1,y1=f.getbbox(txt,anchor="lm")
    s=Image.new("RGBA",(x1-x0+6,y1-y0+6))
    ImageDraw.Draw(s).text((3-x0,3-y0),txt,anchor="lm",font=f,fill=col)
    z=np.array(s,dtype=np.uint16)
    return z[:,:,:3]*z[:,:,3:],255-z[:,:,3:],x0-3,y0-3,round(f.getlength(txt))

def text(im, x,y,txt,n,col=TEXT,align="l",face=2):
    fg,alpha,x0,y0,width=tile(txt,n,col,face)
    x,y=int(x+x0-{"r":1,"c":.5,"l":0}[align]*width),int(y+y0)
    h,w=fg.shape[:2]
    if min(x,y)<0 or x+w>W or y+h>H:
        raise ValueError((txt,x,y,w,h))
    patch=im[y:y+h,x:x+w]
    patch[:]=(fg+patch*alpha+127)//255

def pt(p):
    return tuple(np.rint(np.array(p)*16).astype(int))
def line(im,p,q,c,w=1):
    cv2.line(im,pt(p),pt(q),c,w,cv2.LINE_AA,4)
def poly(im,points,c,w=1,closed=False):
    if len(points)>1:
        cv2.polylines(im,[np.int32(np.rint(np.array(points)*16))],closed,c,w,cv2.LINE_AA,4)
def fill(im,points,c):
    cv2.fillPoly(im,[np.int32(np.rint(np.array(points)*16))],c,cv2.LINE_AA,4)
def dot(im,p,r,c,w=-1):
    cv2.circle(im,pt(p),round(r*16),c,w,cv2.LINE_AA,4)
def dashed(im,p,q,c,w=1,d=11,g=8):
    p,q=np.array(p),np.array(q)
    length=np.linalg.norm(q-p)
    if length<.2:return
    v=(q-p)/length
    for k in np.arange(0,length,d+g):line(im,p+v*k,p+v*min(length,k+d),c,w)
def arrow(im,p,dir,size,col):
    v=np.array(dir,dtype=float)
    v*=size/np.linalg.norm(v)
    side=np.array([-v[1],v[0]])*.53
    fill(im,[p,p-v+side,p-.70*v,p-v-side],col)
def at(im,p,col,r=7):
    dot(im,p,r+3,BG)
    dot(im,p,r,col)
    dot(im,p,r*.42,BG)
def fighter(im,center,heading):
    # Top view symbol, two outward tails and swept wings. Size is symbolic.
    half=np.array([[37,0],[30,2.3],[16,4],[10,7],[8,9],[6,9],[-3,25],[-2,28],
                   [-6,28],[-7,25],[-12,10],[-15,9],[-21,17],[-26,17],
                   [-24,7],[-28,6],[-28,1.5],[-22,0]])
    shape=np.vstack([half, half[-2:0:-1]*[1,-1]])
    c,s=math.cos(heading),math.sin(heading)
    def trans(q): return np.array(q) @ np.array([[c,s],[-s,c]])*.97 + center
    poly(im,trans(shape),BG,7,True)
    fill(im,trans(shape),BLUE)
    poly(im,trans(shape),(172,214,255),1,True)
    for sign in (1,-1):
        line(im,trans((-10,4*sign)),trans((-23,6*sign)),BLUE_LIGHT,2)
    line(im,trans((14,0)),trans((24,0)),TEXT,3)

X0,Y0,S=1749.,285.,.376
def pano_background(frames,poses,points):
    canvas=np.zeros((600,W,2),np.float32)
    for pose, p in zip(poses,points[::5]):
        m=transform(-pose[3],S,p)
        m[:,2]+=m[:,:2]@(112,265)
        xy=np.rint(p).astype(int)-130
        m[:,2]-=xy
        x,y=xy
        canvas[y:y+260,x:x+260]+=cv2.warpAffine(cloud_layer(frames[int(pose[0])]),m,(260,260))
    lum,wt=canvas.transpose(2,0,1)
    a=np.clip(wt*2,0,1)[:,:,None]
    gray=np.clip(lum/np.maximum(wt,1.e-6),0,255)[:,:,None]
    return np.uint8(BG+a*(gray-BG))[:580]

def show_frame(im,raw,turn,p):
    x,y=origin=np.rint(p).astype(int)-125
    m=transform(-turn,S,p-origin)
    m[:,2]+=m[:,:2]@(104,28)
    crop=raw[28:456,104:532]
    bright=cv2.convertScaleAbs(crop,alpha=1.95)
    data=cv2.warpAffine(bright,m,(250,250),flags=cv2.INTER_LINEAR)
    mask=cv2.warpAffine(np.full_like(crop,255),m,(250,250))
    region=im[y:y+250,x:x+250]
    region[mask>127]=cv2.cvtColor(data,cv2.COLOR_GRAY2RGB)[mask>127]
    off=np.array([[-.5,-.5],[427.5,-.5],[427.5,427.5],[-.5,427.5]])
    box=off@m[:,:2].T+m[:,2]+origin
    np.testing.assert_allclose(box.mean(0),p,atol=1e-5)
    poly(im,box,BG,5,True)
    poly(im,box,GOLD,2,True)

def chart_xy(v):
    return np.c_[1157+U*(684/1030),864-v*442]

def base_image(frames,poses,points,drop):
    base=np.empty((H,W,3),np.uint8)
    base[:]=BG
    base[:580]=pano_background(frames,poses,points)
    base[578:952]=PANEL
    for y in (93,577,952):
        line(base,(58,y),(1862,y),EDGE)
    text(base,61,48,"GIMBAL",32,CYAN,face=0)
    line(base,(215,31),(215,65),EDGE,2)
    text(base,245,49,"Can closing range explain the apparent drop?",41,TEXT,face=2)
    text(base,61,144,"Cloud panorama",32,TEXT,face=2)
    law = "Jet Up   ·   Projected aircraft up assumed" if jet_up else "Bank + pitch leveling assumed"
    text(base,363,144,law,27,SUB,face=5)
    # Keep the starting center and both scales fixed. The flatter strip sweeps
    # across the original labels, so put the key beneath it for Jet Up.
    text(base,61,507 if jet_up else 192,"Follow the frame center from right to left. Scale assumes 0.35° per frame width.",24,SUB,face=5)
    text(base,1570,134,"Apparent drop",28,GOLD,"r",2)
    if jet_up:
        dashed(base,(1585,508),(1685,508),SUB,1,10,10)
        text(base,1701,507,"Starting level",22,SUB,face=5)
    else:
        text(base,62,254,"Starting level",22,SUB,face=5)
    dashed(base,(60,Y0),(X0,Y0),SUB,1,10,10)
    poly(base,points[::5],GHOST,2)
    # Map. Square cells share one scale. Future portions of the tracks are pale.
    line(base,(1047,610),(1047,919),EDGE)
    text(base,62,618,"Overhead",31,TEXT)
    text(base,243,618,"Figure 6 model run",24,SUB,face=5)
    text(base,755,618,"Slant range",24,SUB,"r",5)
    for x in np.arange(131,1008,unit):line(base,(x,675),(x,849),GRID)
    for y in np.arange(mapzero[1],851,unit):line(base,(61,y),(1007,y),GRID)
    poly(base,jet[::10],(53,93,142),3)
    poly(base,object_xy[::10],(105,72,88),3)
    dashed(base,jet[0],object_xy[0],(113,141,160),2)
    text(base,62,883,"F/A-18",26,BLUE_LIGHT)
    dashed(base,(213,884),(285,884),(113,141,160),2)
    text(base,302,883,"Start  8.00 NM",24,SUB,face=5)
    text(base,635,883,"Equal scale",22,SUB,"r",5)
    line(base,(657,884),(750,884),TEXT,2)
    for x in (657,750):line(base,(x,878),(x,890),TEXT,2)
    text(base,703,865,"1 NM",18,TEXT,"c")
    text(base,1005,883,"Target",26,PINK,"r")
    # Time plot. Positive downward changes rise on this graph.
    text(base,1091,618,"Downward change",31,TEXT)
    text(base,1860,618,"From the first frame",22,SUB,"r",5)
    for y in [0,.2,.4]:
        a=864-y*442
        line(base,(1157,a),(1841,a),EDGE if y==0 else GRID,1)
        text(base,1142,a,f"{y:.1f}°",21,SUB,"r",5)
    for t in [0,10,20,30]:
        x=1157+684*(t*RATE/1030)
        line(base,(x,687),(x,898),GRID)
        text(base,x,920,f"{t} s",20,SUB,"c",5)
    plot0,plot1=chart_xy(drop),chart_xy(fixed)
    poly(base,plot0[::5],(99,83,61),2)
    poly(base,plot1[::10],(46,95,94),2)
    return base,plot0,plot1

def caption(i):
    if i==0:
        return ("Gold tracks the video. Green shows what the geometry predicts.",
                "Start 2° below the horizontal and assume the target stays a fixed height below the jet.")
    if i<=320:
        return ("The frame drops as the target gets farther away.",
                "With a fixed height difference, the jet would have to look slightly higher.")
    if i<600:
        return ("The jet is closing now. The target is still more than 8 NM away.",
                "Watch how much of the gold curve is complete before the range returns to its starting value.")
    if i<634:
        if jet_up:
            return (f"At 20 s the same clouds give {drop[600]:.3f}° down with Jet Up and {TAB['bank_down'][60]:.3f}° with bank plus pitch.",
                    f"The modeled target is still {dist[600]:.2f} NM away. A fixed height difference predicts {abs(fixed[600]):.3f}° up.")
        return (f"By 20 s the panorama shows {drop[600]/drop[-1]:.0%} of its net drop. The target is still beyond 8 NM.",
                f"At {dist[600]:.2f} NM the frame has dropped {drop[600]:.3f}° of {drop[-1]:.3f}°. A fixed height difference predicts {abs(fixed[600]):.3f}° up.")
    if i<780:
        return ("About 21 seconds in, the range falls below the original 8 NM.",
                "Only now does a fixed height difference predict a sightline lower than the starting angle.")
    if jet_up:
        if i<1030:
            return ("As the jet closes, the frame center rises slightly against the clouds.",
                    "With a fixed height difference the sightline would move farther down.")
        return (f"Jet Up gives a net drop of {drop[-1]:.3f}°. The fixed height difference predicts {fixed[-1]:.3f}°.",
                f"Bank plus pitch gives {TAB['bank_down'][-1]:.3f}° from the same video. The panorama alone cannot measure camera tilt.")
    if i<1030:
        return ("The jet continues to close as the panorama levels off.",
                "The fixed height gap now predicts a much steeper change than we see in the panorama.")
    return ("With a fixed height difference, the predicted drop comes too late to match this stitch.",
            "Leveling by projected aircraft up gives a much smaller drop. The panorama alone cannot measure camera tilt.")


def render(i):
    im=background.copy()
    text(im,1630,48,"SOURCE TIME",21,SUB,"r")
    if i in HOLDS:
        for x in (1652,1663): line(im,(x,39),(x,57),CYAN,4)
    text(im,1858,48,f"{i/RATE:.2f} s",39,TEXT,"r",0)
    text(im,1858,134,f"{drop[i]:.3f}°",48,GOLD,"r",0)
    p=points[i]
    show_frame(im,frames[i],turns[i],p)
    poly(im,points[:i+1],BG,8)
    poly(im,points[:i+1],GOLD,4)
    at(im,points[0],GOLD)
    # Clear of the moving field in both cuts. Keep the overhead cue in sync.
    marked=i>=695
    if marked:
        at(im,points[600],GOLD)
        line(im,points[600]-[0,14],points[600]-[0,82],GOLD,2)
        text(im,points[600,0],points[600,1]-105,"20 s",23,GOLD,"c")
    at(im,p,GOLD,10)
    if p[1]-Y0>8:
        x=p[0]-126
        for c,w in [(BG,6),(TEXT,2)]:
            line(im,(x,Y0),(x,p[1]),c,w)
            dashed(im,(x,p[1]),p-[17,0],c,w,8,6)
        sz=min(13,(p[1]-Y0)/3)
        arrow(im,[x,Y0],[0,-1],sz,TEXT)
        arrow(im,[x,p[1]],[0,1],sz,TEXT)

    text(im,1004,618,f"{dist[i]:.2f} NM",38,TEXT,"r",0)
    poly(im,jet[:i+1],BLUE_LIGHT,5)
    poly(im,object_xy[:i+1],PINK,4)
    if i>480:
        arrow(im,jet[290],jet[290]-jet[280],16,BLUE_LIGHT)
        arrow(im,object_xy[300],object_xy[300]-object_xy[290],14,PINK)
    if marked:
        at(im,jet[600],GOLD,6)
        text(im,jet[600,0],jet[600,1]-36,"20 s",21,GOLD,"c")
    line(im,jet[i],object_xy[i],(221,233,241),2)
    fighter(im,jet[i],yaw[i])
    at(im,object_xy[i],PINK,11)

    direct="up" if fixed[i]<-.0005 else "down" if fixed[i]>.0005 else ""
    text(im,1092,660,f"Panorama   {drop[i]:.3f}°",24,GOLD)
    text(im,1422,660,f"Fixed height gap   {abs(fixed[i]):.3f}° {direct}",24,GREEN)
    x=plot0[i,0]
    dashed(im,(x,686),(x,898),SUB,1,6,5)
    for plot,col in [(plot0,GOLD),(plot1,GREEN)]:
        poly(im,plot[:i+1],col,4)
        if marked: at(im,plot[600],col,5)
        at(im,plot[i],col,8)

    title,note=caption(i)
    line(im,(62,982),(62,1051),GOLD,5)
    text(im,89,994,title,32,TEXT,face=0)
    text(im,89,1037,note,25,SUB,face=5)
    return im


def movie():
    command=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
             "-s",f"{W}x{H}","-framerate","30000/1001","-i","pipe:0","-an",
             "-vf","scale=out_color_matrix=bt709,format=yuv420p","-colorspace","bt709",
             "-color_trc","bt709","-color_primaries","bt709",
             "-vcodec","libx264","-crf","15","-preset","fast","-movflags","+faststart",str(MOVIE)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc, timeline.open("w",newline="") as csvout:
        csvfile=csv.writer(csvout,lineterminator="\n")
        csvfile.writerow(["source_frame","time_s","output_first","output_s","pictures","slant_nm",
                          "jet_x_nm","jet_y_nm","target_x_nm","target_y_nm",
                          "stitched_down_deg","fixed_down_deg"])
        output=0
        for i in U:
            if i%100==0: print("Source picture",i,flush=True)
            pixels=render(i).tobytes()
            count=HOLDS.get(i,0)+1
            for _ in range(count):
                proc.stdin.write(pixels)
            csvfile.writerow([i,f"{i/RATE:.6f}",output,f"{output/RATE:.6f}",count]+[
                f"{x:.8f}" for x in (dist[i], *plane[i,:2], *target[i,:2], drop[i], fixed[i])])
            output+=count
        proc.stdin.close()
        if proc.wait()!=0: raise RuntimeError("FFmpeg failed")
        assert output == 1556
        print(MOVIE, output, output/RATE)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render",action="store_true")
    parser.add_argument("--jet-up",action="store_true",help="Use projected aircraft up and write separate files")
    parser.add_argument("--dejavu", action="store_true", help="Use Matplotlib fonts even if Avenir Next is available")
    parser.add_argument("--stills",type=int,nargs="+",default=[600],help="Zero-based WMV picture numbers (default 600)")
    args=parser.parse_args()
    if not all(0 <= i < len(U) for i in args.stills):
        parser.error("Use WMV pictures 0 to 1030.")
    OUT.mkdir(parents=True,exist_ok=True)
    use_avenir = AVENIR.is_file() and not args.dejavu
    jet_up=args.jet_up
    stem="Gimbal-Jet-Up" if jet_up else "Gimbal"
    MOVIE=OUT/f"{stem}-Drop-and-Range.mp4"
    timeline=OUT/("timeline-jet-up.csv" if jet_up else "timeline.csv")
    frames=decode()
    additive,projected=registrations()
    poses=projected if jet_up else additive
    points=interp(poses[:,1:3],5)*S+(X0,Y0)
    drop=interp(poses[:,2],5)*SCALE
    turns=interp(poses[:,3],5)
    np.testing.assert_allclose(drop[::10],TAB["projected_down" if jet_up else "bank_down"],rtol=0,atol=1e-7)
    assert np.linalg.norm(points[695:]-points[600],axis=1).min()>124
    assert fixed[600]<0<drop[600] and dist[600]>dist[0]
    if jet_up:
        assert drop[-1]<drop[600]<fixed[-1]
    else:
        assert round(drop[600]/drop[-1],2)==.98
    assert dist[1:634].min()>dist[0]>dist[634:].max()
    background,plot0,plot1=base_image(frames,poses,points,drop)
    for i in args.stills:
        Image.fromarray(render(i)).save(OUT/f"{stem}-{i:04}.png")
    if args.render:
        movie()
