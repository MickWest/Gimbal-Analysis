"""Render S03 chart and optionally a frame-synchronized comparison from the original WMV."""
from pathlib import Path
import subprocess as sp
import sys,json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import StrMethodFormatter
from redline import decode,out

tab=np.genfromtxt("data/straight-paths.csv",names=True,delimiter=",")
diag=np.genfromtxt("data/straight-diagnostics.csv",names=True,delimiter=",")
stats=json.loads(Path("data/straight-fit.json").read_text())["models"]
s=stats["smooth"]
ts=tab["seconds"]
params=s["parameters"]
ink="#142f43"
sub="#456272"
teal="#008384"
orange="#df5d16"
sky="#2564ad"
grey="#8899a1"
grid="#dce5e9"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"text.color":ink,
                     "axes.edgecolor":grid,"ytick.color":sub,"xtick.color":sub})
settings=(f"{params['range_nm']:.1f} NM initially     /     {params['speed_kt']:.0f} kt true airspeed"
          f"     /     {s['alt_ft']:,.0f} ft constant altitude     /     One heading")
def chart(ax,kind,movie=False):
    ax.set_xlim(0,ts[-1])
    ax.set_xticks([0,5,10,15,20,25,30,ts[-1]],["0","5","10","15","20","25","30","34.4"])
    ax.set_axisbelow(True)
    ax.grid(axis="y",color=grid,linewidth=.85)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6,labelsize=10 if movie else 11)
    ax.axvspan(ts[867],ts[924],color="#eee8d6",alpha=.7,lw=0)
    if kind in ("up","left"):
        ax.plot(ts,tab[kind],c=teal,lw=3.5 if kind=="left" else 2.2,label="WMV measurement")
        ax.plot(ts,tab["smooth_"+kind],c=orange,lw=2,dashes=(5,3),label="Level jet with fitted roll")
        if kind=="left":
            ax.set_ylim(-150,4420)
            ax.set_yticks(range(0,4201,1000))
            ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
            title="Horizontal   /   pixels left"
        else:
            if not movie:
                ax.plot(ts,tab["fixed_level_up"],c=grey,lw=1.9,linestyle=":",label="Refit at original leveling")
                ax.set_ylim(-75,4)
            else:ax.set_ylim(-56,4)
            title="Vertical   /   pixels up"
    if kind=="error":
        ax.axhline(0,color=sub,lw=.9)
        ax.plot(ts,tab["smooth_dx"],lw=1.1,c=sky,label="Horizontal")
        ax.plot(ts,tab["smooth_dy"],lw=1.1,c=orange,label="Vertical")
        ax.set_ylim(-4.05,4.05)
        ax.set_yticks([-4,-2,0,2,4])
        title="Error   /   model minus video, pixels"
        ax.legend(loc="upper right",fontsize=9.5,ncol=2,framealpha=.9,edgecolor="none",borderaxespad=0)
    if kind=="roll":
        ax.axhline(0,color=sub,lw=.9)
        ax.plot(ts[::5],diag["roll_correction_deg"],lw=2.2,c=ink)
        ax.scatter(ts[np.arange(0,1031,206)],[params["roll_at_"+str(k)] for k in range(0,1031,206)],
                   c=orange,edgecolor="white",linewidth=1,s=58,zorder=3,clip_on=False)
        ax.set_ylim(-3.2,2.2)
        ax.set_yticks([-3,-2,-1,0,1,2])
        title="Roll correction   /   degrees clockwise"
    ax.set_title(title,loc="left",pad=9,color=ink,size=13 if movie else 15,weight="bold")

def figure():
    fig=plt.figure(figsize=(15,9.3),facecolor="white")
    fig.text(.044,.938,"GIMBAL    /    One straight, level flight path",weight="bold",size=23)
    fig.text(.045,.889,settings,color=sub,size=13)
    panels=[]
    for k,x,y in [("left",.076,.547),("up",.567,.547),("error",.076,.179),("roll",.567,.179)]:
        ax=fig.add_axes([x,y,.392,.241])
        chart(ax,k)
        panels.append(ax)
        if y<.3:ax.set_xlabel("Seconds from first WMV frame",labelpad=6,color=sub)
    h,l=panels[1].get_legend_handles_labels()
    fig.legend(h,l,loc="center left",bbox_to_anchor=(.038,.844),ncol=3,frameon=False,fontsize=12)
    fig.text(.951,.837,"Shading marks the long turn",ha="right",size=11,color=sub)
    fig.text(.045,.064,f"RMS error     {s['rms'][0]:.2f} px horizontal     /     {s['rms'][1]:.2f} px vertical",size=14,weight="bold")
    fig.text(.045,.025,"The orange fit uses six roll adjustments estimated from these same images. The dotted line shows the vertical result with camera leveling fixed.",color=sub,size=11.5)
    fig.savefig(out/"Straight.png",dpi=135)
    plt.close(fig)

if __name__=="__main__":
    figure()
def movie():
    import cv2 as cv
    from PIL import Image,ImageDraw,ImageFont
    from functools import lru_cache
    frames=decode()
    W,H=1600,900
    fig=plt.figure(figsize=(16,9),dpi=100,facecolor="white")
    fig.text(.031,.938,"GIMBAL    /    Straight and level",weight="bold",size=22)
    fig.text(.032,.894,settings,color=sub,size=13)
    fig.text(.033,.827,"Released WMV   /   Original orientation",size=13,weight="bold")
    axes=[]
    for k,y in [("left",.665),("up",.387),("error",.117)]:
        ax=fig.add_axes([.522,y,.448,.174])
        chart(ax,k,True)
        axes.append(ax)
    fig.text(.75,.062,"Seconds from first frame",ha="center",size=11,color=sub)
    handles=[Line2D([0],[0],color=teal,lw=3),Line2D([0],[0],color=orange,lw=2,dashes=(5,3))]
    fig.legend(handles,["Video","Straight jet with fitted roll"],loc="upper right",bbox_to_anchor=(.977,.976),
               ncol=2,frameon=False,fontsize=13)
    fig.text(.033,.221,"Current frame",color=sub,size=11)
    fig.text(.174,.221,"Elapsed",color=sub,size=11)
    fig.text(.30,.221,"Roll correction",color=sub,size=11)
    fig.text(.033,.115,"Six roll corrections were fitted to the cloud motion.",weight="bold",fontsize=13)
    fig.text(.033,.078,"The shaded interval marks the long image rotation.",color=sub,size=12)
    fig.text(.033,.039,"Full-clip RMS     0.95 px horizontal     /     0.59 px vertical",color=sub,size=12)
    fig.canvas.draw()
    canvas=np.asarray(fig.canvas.buffer_rgba())[:,:,:3].copy()
    assert canvas.shape==(H,W,3)
    @lru_cache(None)
    def face(size):
        from matplotlib.font_manager import FontProperties,findfont
        return ImageFont.truetype(findfont(FontProperties(family="DejaVu Sans",weight="bold")),size)
    roll=np.interp(tab["frame"],diag["frame"],diag["roll_correction_deg"])
    cmd=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1600x900",
         "-r","30000/1001","-i","-","-an","-c:v","libx264","-threads","4","-preset","veryfast",
         "-crf","16","-pix_fmt","yuv420p","-movflags","+faststart",str(out/"Straight.mp4")]
    enc=sp.Popen(cmd,stdin=sp.PIPE)
    for i,frame in enumerate(frames):
        rgb=canvas.copy()
        rgb[168:648,52:692]=frame[:,:,None]
        for ax in axes:
            x=round(ax.transData.transform((ts[i],0))[0])
            a,b=round(H-ax.bbox.y1),round(H-ax.bbox.y0)
            cv.line(rgb,(x,a),(x,b),(35,60,78),2,cv.LINE_AA)
        for ax,key,col in [(axes[0],"left",teal),(axes[1],"up",teal),
                           (axes[2],"smooth_dx",sky),(axes[2],"smooth_dy",orange)]:
            x,y=ax.transData.transform((ts[i],tab[key][i]))
            pt=(round(x),round(H-y))
            cv.circle(rgb,pt,6,(255,255,255),-1,cv.LINE_AA)
            cv.circle(rgb,pt,4,tuple(bytes.fromhex(col[1:])),-1,cv.LINE_AA)
        img=Image.fromarray(rgb[704:758,50:717])
        draw=ImageDraw.Draw(img)
        for x,txt in [(3,f"{i} / 1030"),(229,f"{ts[i]:.2f} s"),(430,f"{roll[i]:+.2f}°")]:
            draw.text((x,4),txt,font=face(25),fill=ink)
        rgb[704:758,50:717]=img
        enc.stdin.write(rgb.tobytes())
    enc.stdin.close()
    assert enc.wait()==0
    plt.close(fig)

if __name__=="__main__" and "--movie" in sys.argv:
    movie()
