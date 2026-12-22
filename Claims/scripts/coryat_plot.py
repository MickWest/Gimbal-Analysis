"""S07. Animate the near reconstruction as the observer's path is straightened."""
from pathlib import Path
import sys, csv, subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from coryat import plane, initial, NM, FT, d, pink, norm

out=Path("out")
case="Paper ray approximation"
rows=[r for r in csv.DictReader(open("data/coryat-sources.csv")) if r["case"]==case]
def read(k):
    return np.array([[float(r[k+"_"+a+"_m"]) for a in "xyz"] for r in rows])
P,C,T=map(read,["camera","control","far"])
A=8*NM*initial
assert np.ptp(T[:,2])<1e-5
def side(X):
    return np.column_stack(((X-A)@d, (X[:,2]-A[2])/FT))
def make(q):
    cam=P+q*(C-P)
    inferred,k=plane(cam,T)
    x=side(inferred)
    return cam[:,:2]/NM,x,x[:,0].max()-x[-1,0]
p,N,back=make(0)
c,M,noback=make(1)
near=side(pink)
assert abs(back-385.36)<.1 and noback==0 and np.allclose(N[[0,-1]],M[[0,-1]])
ink, muted, grid="#102c42","#425d70","#dfe8ec"
blue, teal, magenta="#1856ae","#008171","#cc257a"
fig=plt.figure(figsize=(16,9),dpi=120,facecolor="white")
plt.rcParams.update({"font.size":14,"text.color":ink,"font.family":"DejaVu Sans"})
left=fig.add_axes([.075,.266,.242,.44])
right=fig.add_axes([.406,.266,.537,.44])
title=fig.text(.046,.855,"",size=27,weight="bold")
fig.text(.047,.93,"GIMBAL     /     CORYAT CURVE     •     CONTROLLED EXAMPLE",size=14,color=muted,weight="bold")
fig.text(.047,.797,"One straight, level source starts at 38.43 NM. Intersect each sightline with the same vertical plane starting at 8 NM.",size=15,color=muted)
fig.text(.054,.734,"Observer’s route from above",size=17,weight="bold")
fig.text(.405,.734,"Apparent near path from the side",size=17,weight="bold")
for ax in [left,right]:
    ax.tick_params(length=0,pad=8,labelsize=12,colors=muted)
    ax.grid(color=grid,lw=.85)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():spine.set_visible(False)
left.set_aspect("equal",adjustable="box")
left.set_ylim(-.13,2.08)
left.set_xlim(-1.47,.6)
left.set_xticks([-1,-.5,0,.5])
left.set_xlabel("East  (NM)",color=muted,labelpad=7,size=13)
left.set_ylabel("North  (NM)",color=muted,labelpad=8,size=13)
right.set_ylim(-60,300)
right.set_xlim(-100,2530)
right.set_xlabel("Distance along the assumed −20° track  (m)",color=muted,labelpad=7,size=13)
right.set_ylabel("Height change  (ft)",color=muted,labelpad=9,size=13)
right.set_yticks([-50,0,50,100,150,200,250,300])
right.set_xticks([0,500,1000,1500,2000,2500])
left.text(.105,.01,"Start",va="center",size=12,weight="bold")
left.text(-.90,1.95,"End",va="center",size=12,weight="bold")
right.text(10,38,"Start",ha="left",size=12,weight="bold")
right.text(1885,270,"End",ha="right",size=12,weight="bold")
right.plot(*near.T,color=magenta,lw=6.7,alpha=.73,solid_capstyle="round")
for ax,U,V in [(left,p,c),(right,N,M)]:
    ax.plot(*U.T,color=blue,lw=2.7)
    ax.plot(*V.T,color=teal,lw=2.7,ls=(0,(5,3)))
legend=[Line2D([0],[0],color=q,lw=w,ls=ls) for q,w,ls in [(blue,3,"-"),(teal,3,"--"),(magenta,6,"-")]]
fig.legend(legend,["Turning observer","Straightened observer","Figure 6 target"],loc="center",
            bbox_to_anchor=(.5,.149),frameon=False,ncol=3,fontsize=14,columnspacing=2.3)
caption=fig.text(.05,.082,"",size=16,weight="bold")
fig.text(.05,.032,"Blue uses approximate Figure 6 rays. Both routes share endpoints. Height is exaggerated. No camera roll was fitted here.",color=muted,size=13)
title.set_text("Straightening the observer’s route removes the hook")
caption.set_text("The false near path doubles back 385 m. With the observer flying straight, it still rises 257 ft but never reverses.")
fig.savefig(out/"Coryat.png")
if "--movie" in sys.argv:
    command=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s","1920x1080",
             "-r","24","-i","-","-an","-c:v","libx264","-preset","fast","-crf","16","-pix_fmt","yuv420p",
             "-movflags","+faststart",str(out/"Coryat.mp4")]
    overlay=[]
    for ax in [left,right]:
        curve,=ax.plot([],[],color=ink,lw=2.3,zorder=5)
        dot,=ax.plot([],[],"o",mec="white",mew=1.6,ms=13,color=ink,zorder=6)
        overlay.append((curve,dot))
    def ease(t):
        a=np.clip(t,0,1)
        return a*a*(3-2*a)
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
        for i in range(24*17):
            t=i/24
            u=ease((t-4.75)/2.9)-ease((t-12)/2.75)
            a,y,b=make(u)
            if t<4.75:
                title.set_text("A turning observer can generate a false hook")
                caption.set_text("Follow the two dots. The reconstructed target reverses while the actual source flies straight and level.")
                k=min(1,t/4.25)
            elif t<7.65 or 12<=t<14.75:
                title.set_text("Change only the observer’s path" if t<8 else "Restore the observer’s turn")
                caption.set_text(f"The sightlines change. The inferred return is now {b:.0f} m. Both endpoints stay fixed.")
                k=None
            elif t<12:
                title.set_text("The same distant source, seen from a straight route")
                caption.set_text("The near path still rises 257 ft between its endpoints. It never doubles back.")
                k=min(1,(t-7.65)/4.05)
            else:
                title.set_text("The hook returns with the observer’s turn")
                caption.set_text("The false near track doubles back 385 m. The published target doubles back 409 m.")
                k=None
            for (line,dot),v in zip(overlay,[a,y]):
                line.set_data(*v.T)
                if k is None:
                    dot.set_data([],[])
                else:
                    dot.set_data(*[[np.interp(k,np.linspace(0,1,len(v)),z)] for z in v.T])
            fig.canvas.draw()
            proc.stdin.write(fig.canvas.buffer_rgba())
        proc.stdin.close()
        assert proc.wait()==0
