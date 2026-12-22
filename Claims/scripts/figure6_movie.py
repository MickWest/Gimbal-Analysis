"""Rotate the published sightline fan in three dimensions. No trajectory is optimized."""
from pathlib import Path
from functools import lru_cache
import subprocess, sys
import numpy as np
from scipy.optimize import least_squares
import cv2
from PIL import Image, ImageDraw, ImageFont
from matplotlib import colormaps, font_manager

out=Path("out")
out.mkdir(exist_ok=True)
W,H,FPS,SECONDS=1920,1080,24,24
tab=np.loadtxt("data/figure6-tracks.csv",delimiter=",",skiprows=1)
jet=tab[:,1:4]
obj=tab[1:,4:]
assert len(jet)==104 and np.all(jet[:,2]==0.) and np.isnan(tab[0,4:]).all()
ray=obj-jet[1:]
far=jet[1:]+10*ray/np.linalg.norm(ray,axis=1)[:,None]
P=np.concatenate([jet,obj,far])
colors=np.uint8(colormaps["jet"](np.linspace(0,1,len(far)))[:,:3]*255)
center=np.array([-4.,3.5,-.175])


def project(points,az,el,scale,depth,vertical):
    a,e=np.deg2rad([az,el])
    x,y,z=((points-center)*[1,1,vertical]).T
    side=x*np.cos(a)+y*np.sin(a)
    along=-x*np.sin(a)+y*np.cos(a)
    down=-along*np.sin(e)-z*np.cos(e)
    return np.column_stack([side,down])*scale/(1+depth*(along*np.cos(e)-z*np.sin(e)))[:,None]


# Reproduce the diagram viewpoint only. First, last, rightmost landmark on each curve.
marks=np.array([[908,876],[1738,781],[1833,805],[1362,701],[1591,680],[1638,683],
                [1405,684],[1561,660],[1609,664]])
def gaps(v):
    p=project(P,*v)
    return marks-np.concatenate([x[[0,-1,x[:,0].argmax()]] for x in np.split(p,[104,207])])
def residue(v):
    g=gaps(v)
    return (g-g.mean(0)).ravel()
v0=least_squares(residue,[55,3,480,.08,.5]).x
offset=gaps(v0).mean(0)
print("Slide view",v0,offset,"landmark RMS",np.sqrt(np.mean(residue(v0)**2)),flush=True)
assert abs(residue(v0)).max()<5
src=Image.open("local/stills/565.png").convert("RGB").crop((875,638,1864,915))
width=1680
factor=width/src.width
src=src.resize((width,round(src.height*factor)),Image.Resampling.LANCZOS)
srcxy=(120,540-src.height//2)
shift=(offset-[875,638])*factor+srcxy
ring=(np.array([1786,797])-[875,638])*factor+srcxy
outline=np.array([69,39])*factor
xy=project(jet,*v0)+offset
idx=np.where(np.linalg.norm((xy-[1786,797])/[69,39],axis=1)<1)[0]
print("Approximate red selection",tab[idx[[0,-1]],0],flush=True)
assert idx[0]>=50 and idx[-1]==103
ink=(19,44,62)
black=(18,20,24)
muted=(65,91,107)
pink=(232,40,137)
magenta=(171,15,100)
red=(206,34,44)
white=(255,255,255)
linegray=(216,227,234)
@lru_cache(None)
def font(n,bold):
    prop=font_manager.FontProperties(family="DejaVu Sans",weight="bold" if bold else "normal")
    return ImageFont.truetype(font_manager.findfont(prop),n)
def text(draw,x,y,s,n=32,color=ink,bold=False,anchor="lm",stroke=0):
    draw.text((int(x),int(y)),s,font=font(n,bold),fill=color,anchor=anchor,
              stroke_width=stroke,stroke_fill=white)
def step(t,t0,t1):
    u=np.clip((t-t0)/(t1-t0),0.,1.)
    return u*u*u*(10+u*(6*u-15))
def cross(a,b,f):
    return a+(b-a)*f
def pts(q):
    return np.int32(np.rint(q*16))
def path(im,q,col,w):
    cv2.polylines(im,[pts(q)],False,tuple(map(int,col)),w,lineType=cv2.LINE_AA,shift=4)
def dot(im,p,r,col):
    cv2.circle(im,tuple(pts(p)),r*16,col,-1,lineType=cv2.LINE_AA,shift=4)
def track_at(x,f):
    j=min(len(x)-2,int(f))
    return cross(x[j],x[j+1],f-j)


def draw_frame(t):
    lift=step(t,5.8,10.1)
    lower=step(t,12.3,16.4)
    stretch=step(t,17.2,19.4)
    fade=step(t,1.75,2.7)
    view=step(t,5.8,8.4)
    az=v0[0]*(1-lift)-20*lower
    el=cross(v0[1],90,lift)-90*lower
    vert=cross(v0[4],1,view)+7*stretch
    q=project(P,az,el,1,v0[3]*(1-view),vert)
    lo,hi=q.min(0),q.max(0)
    # Smoothly contain the changing silhouette within the plot area.
    scale=( ((hi[0]-lo[0])/1620)**8+((hi[1]-lo[1])/605)**8 )**(-1/8)
    s0=project(P,*v0)*factor+shift
    limits=s0.max(0)-s0.min(0)
    size=((limits[0]/1620)**8+(limits[1]/605)**8)**(1/8)
    target=cross((s0.max(0)+s0.min(0))/2,np.array([960,546]),view)
    q=(q-(lo+hi)/2)*scale*cross(size,1,view)+target
    j,o,f=np.split(q,[104,207])
    im=np.full((H,W,3),255,np.uint8)
    if lower>.99:
        path(im,np.array([[140,j[0,1]],[1775,j[0,1]]]),linegray,2)
    # Time-coded rays extend past the target to 10 NM as in the original program.
    whiten=.36*step(t,3.5,6)+.42*step(t,13,16.4)
    for p,end,c in zip(j[1:],f,colors):
        path(im,np.array([p,end]),cross(c.astype(float),255,whiten),2)
    path(im,j,white,13)
    path(im,j,black,8)
    path(im,o,white,13)
    path(im,o,pink,8)
    # Follow the portion enclosed by the source ellipse as the camera turns.
    span=j[idx]
    box=(span.min(0)+span.max(0))/2
    extent=(span.max(0)-span.min(0))*.64+[25,32]
    ell=box+(ring-(s0[idx].min(0)+s0[idx].max(0))/2)*(1-view)
    radius=extent+(outline-(np.ptp(s0[idx],axis=0)*.64+[25,32]))*(1-view)
    cv2.ellipse(im,tuple(pts(ell)),tuple(pts(radius)),0,0,360,red,5,cv2.LINE_AA,shift=4)
    play=(3.15<=t<=5.8 or 10.12<=t<=12.28 or 19.4<=t)
    if play:
        if t<6: u=(t-3.15)/2.4
        elif t<13: u=(t-10.12)/2.1
        else: u=(t-19.4)/3.28
        k=np.clip(u,0,1)*(len(o)-1)
        # Reproject physically simultaneous positions on both paths.
        m=track_at(j[1:],k)
        n=track_at(o,k)
        path(im,np.array([m,n]),(72,116,163),3)
        for p,c in [(m,black),(n,pink)]:
            dot(im,p,15,white)
            dot(im,p,11,c)
    film=Image.fromarray(im)
    if fade<1:
        fg=Image.new("RGB",(W,H),white)
        fg.paste(src,srcxy)
        film=Image.blend(fg,film,float(fade))
    d=ImageDraw.Draw(film)
    def leader(p,dx,dy,caption,color):
        x,y=p
        endx=np.clip(x+dx,245,1670)
        endy=np.clip(y+dy,258,841)
        d.line([(x,y),(endx,endy)],fill=color,width=3)
        text(d,endx,endy,caption,31,color,True,"mm",5)
    if 2.7<=t:
        leader(j[81],-52-180*lift*(1-lower),137,"F/A-18F",black)
        leader(o[43],-82+298*lift*(1-lower),-111,"Modeled object",magenta)
    if t<2.7:
        title="Which track is inside the red oval?"
        note="The diagram as shown at 09:25 in Marik’s video."
        phase="ORIGINAL SLIDE"
    elif t<6:
        title="The circled black line is the recording jet"
        note="Each colored line starts at the F/A-18F and passes through the pink target path."
        phase="DIAGRAM VIEW"
    elif t<12.35:
        title="Seen from above, the jet turns left"
        note="The red oval follows the same section of the black track as the viewpoint changes."
        phase="OVERHEAD" if t>=10.1 else "ROTATING TO OVERHEAD"
    elif t<17.2:
        title="The black curve flattens at eye level"
        note="The jet stays at one altitude in all 104 samples of this reconstruction."
        phase="LEVEL VIEW" if lower>.999 else "ROTATING TO LEVEL"
    else:
        title="The pink path is the one that climbs"
        note="From its lowest point, the modeled object gains 301 ft. The jet’s altitude change is zero."
        phase=f"HEIGHT SCALE    ×{vert:.1f}"
    text(d,90,58,"GIMBAL     /     FIGURE 6     •     8 NM RECONSTRUCTION",25,muted,True)
    text(d,1830,58,phase,25,muted,True,"rm")
    text(d,88,133,title,56,ink,True)
    if t>=2.7:
        for x,c,s in [(92,black,"F/A-18F"),(417,pink,"Modeled object")]:
            d.line([x,212,x+70,212],fill=c,width=8)
            text(d,x+88,212,s,29,ink)
        for i,c in enumerate(colors):
            d.line((886+i,207,886+i,216),fill=tuple(c))
        text(d,1007,212,"Sightlines, earlier to later",29,ink)
        if play:
            text(d,1828,212,f"Frame {round(11+10*k):04d}",29,ink,True,"rm")
    d.line([90,896,1830,896],fill=linegray,width=3)
    text(d,90,950,note,34,ink,True)
    text(d,90,1020,"Peings & von Rennenkampff   •   AIAA 2023-4101   /   Fig. 6     •     3D redraw from the published model",25,muted)
    return film


if __name__=="__main__":
    if "--movie" in sys.argv:
        cmd=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-vcodec","rawvideo","-s","1920x1080",
             "-pix_fmt","rgb24","-r",str(FPS),"-i","-","-an","-c:v","libx264","-crf","15","-preset","fast",
             "-pix_fmt","yuv420p","-movflags","+faststart",str(out/"Figure6.mp4")]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for i in range(FPS*SECONDS):
                proc.stdin.write(draw_frame(i/FPS).tobytes())
            proc.stdin.close()
            assert proc.wait()==0
    else:
        contact=Image.new("RGB",(960,1620),white)
        for i,t in enumerate([1,3,5.3,6.9,7.55,8.3,10.8,13.8,14.6,15.5,16.6,23.5]):
            contact.paste(draw_frame(t).resize((480,270),Image.Resampling.LANCZOS),((i%2)*480,(i//2)*270))
        contact.save(out/"figure6-frames.jpg",quality=92)
