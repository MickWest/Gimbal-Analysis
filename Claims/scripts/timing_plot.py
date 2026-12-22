"""Timing plate. Plot one-frame velocities and, separately, the original speed time stamps."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from frame_timing import compute, events, DT, F, start, mid, end, old, observed, out, turn

series=compute()
low,ground,air=events(series)
assert (low,ground,air)==(285,773,947)
at=900
rotation=observed["rotation_percent"]
f=observed["label"]
height=series["model_height_ft"]
xmid=F[:-1]+.5
vel=series["v"]
px=[observed["projected_"+k+"_up"] for k in ("center","patch","arms","ring")]
pct=[100*k[at-771]/k[end-771] for k in px]
index=lambda k:int(old["mean_"+k+"_kt"].argmin())
assert [(old["label"][index(k)],old["mean_center"][index(k)]) for k in ("ground","air")]==[(711,751),(891,931)]
assert round(pct[0])==80 and round(rotation[at-771])==60

W,H=1440,1860
fig=plt.figure(figsize=(W/100,H/100),dpi=100,facecolor="white")
plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42,"axes.unicode_minus":True})
ink="#102b41"
muted="#455f72"
grid="#d9e3e8"
ochre="#965906"
pale="#fff0cb"
teal="#007569"
navy="#214aa5"
rust="#b04713"
purple="#794779"
red="#b2253a"
slate="#596a80"
violet="#6040ac"
def note(x,y,s,size=14,c=ink,w="normal",ha="left"):
    return fig.text(x/W,1-y/H,s,fontsize=size,color=c,ha=ha,va="center",weight=w)
def rect(x,y,w,h,c):
    fig.add_artist(Rectangle((x/W,1-(y+h)/H),w/W,h/H,transform=fig.transFigure,
                              fc=c,ec="none",zorder=-1))
def rule(y):
    rect(55,y,W-110,2,grid)
def key(x,y,col,s,ls="-"):
    fig.add_artist(Line2D([x/W,(x+41)/W],[1-y/H]*2,color=col,lw=2.8,ls=ls))
    note(x+53,y,s,13.3,col,"bold")
def chart(x,y,w,h,xrange,yrange,yticks,xticks=(),suffix="",shade=False):
    a=fig.add_axes([x/W,1-(y+h)/H,w/W,h/H])
    a.set_xlim(*xrange)
    a.set_ylim(*yrange)
    a.set_yticks(yticks,[str(z).replace("-","−")+suffix for z in yticks])
    a.set_xticks(xticks)
    a.tick_params(length=0,pad=8,labelsize=12.5,colors=muted)
    for sp in a.spines.values():sp.set_visible(False)
    a.set_axisbelow(True)
    a.grid(axis="y",color=grid,lw=.85)
    if shade:
        a.axvspan(start,end,color=pale,lw=0,zorder=-2)
    return a
def point(a,x,y,c,r=9):
    a.plot(x,y,"o",color=c,ms=r,mec="white",mew=1.55,zorder=7,clip_on=False)
def call(a,x,y,tx,ty,top,bottom,col,ha="left",align="above"):
    # Line leaders end just outside the text.
    sign=1 if align=="above" else -1
    a.annotate("",xy=(x,y),xytext=(tx,ty),arrowprops=dict(arrowstyle="-",color=col,lw=1.3,
               shrinkA=1,shrinkB=4),zorder=4)
    def one(s,dist,sz,weight):
        a.annotate(s,(tx,ty),xytext=(0,dist),textcoords="offset points",
                   fontsize=sz,color=col,ha=ha,va="center",weight=weight,zorder=9,
                   bbox=dict(fc="white",ec="none",pad=.85,alpha=.96))
    one(top,sign*17+8,14.1,"bold")
    one(bottom,sign*17-8,12.1,"normal")
    point(a,x,y,col,9)
def mark(a,x,c,alpha=.85):
    a.axvline(x,lw=1.3,color=c,ls=(0,(4,4)),alpha=alpha,zorder=1)
def zero(a):
    a.axhline(0,lw=1.2,color="#a0b2bc",zorder=0)

# The 8 NM model, at the scale of the whole recording.
note(55,42,"GIMBAL    /    8 NM RECONSTRUCTION AND RELEASED VIDEO",14,navy,"bold")
note(1384,42,"1,031 FRAMES    •    34.37 s",13,muted,"bold","right")
note(54,95,"When do the climb, reversal and rotation occur?",28,ink,"bold")
note(56,147,f"Relative to the 50% angle crossing, the modeled climb starts {(mid-low)*DT:.2f} s earlier and the ground reversal occurs {(mid-ground)*DT:.2f} s earlier.",16)
rule(184)
note(55,222,"01    Modeled altitude change",17,ink,"bold")
note(505,222,"Feet from frame 1",13,muted)
rect(1015,211,32,22,pale)
note(1058,222,"10–90% of the long rotation",13,ochre,"bold")
xx,ww=126,1245
a=chart(xx,252,ww,166,(1,1031),(-65,300),[0,100,200],shade=True)
zero(a)
a.plot(F,height,lw=3,c=teal,zorder=3)
mark(a,mid,navy,.55)
call(a,low,height[low-1],243,82,f"Frame {low}   ·   {DT*(low-1):.2f} s","Low point, then a climb",teal,"right")
call(a,mid,height[mid-1],786,199,"Frame 891   ·   29.70 s","50% angle crossing",navy,"right")
a.annotate("",(mid,40),(low,40),arrowprops=dict(arrowstyle="<->",lw=1.3,color=muted))
a.text((low+mid)/2,40,"20.22 s",color=muted,va="center",ha="center",fontsize=13.4,weight="bold",
        bbox=dict(fc="white",ec="none",pad=2))

note(55,457,"02    Modeled along-track velocity",17,ink,"bold")
note(565,457,"Knots   ·   One-frame steps",13,muted)
key(837,457,navy,"Over ground")
key(1100,457,rust,"Relative to the air")
b=chart(xx,489,ww,201,(1,1031),(-198,465),[-100,0,200,400],[1,100,200,300,400,500,600,700,800,900,1031],shade=True)
zero(b)
mark(b,mid,navy,.55)
for k,c in [("ground",navy),("air",rust)]:
    b.plot(xmid,vel[k+"_along_kt"],lw=2.65,c=c,zorder=3)
call(b,ground,0,653,-38,f"Frame {ground}   ·   {DT*(ground-1):.2f} s","Ground direction reverses",navy,"right","below")
call(b,air,0,996,228,f"Frame {air}   ·   {DT*(air-1):.2f} s","Air component changes sign",rust,"right")
note(56,752,"Earlier ten-frame model",13,muted,"bold")
note(340,752,"Climb at frame 281    •    Ground reversal at frame 771    •    Air component changes sign at frame 941",13,muted)
rule(786)

# Both image plots use the original measurement convention and the same zoom.
note(55,826,"03    Apparent rotation in the video",17,ink,"bold")
note(1380,826,"DETAIL    /    FRAMES 840–960",13,muted,"bold","right")
c=chart(xx,858,ww,182,(840,960),(-12,113),[0,50,100],suffix="%",shade=True)
c.plot(f,rotation,c=violet,lw=3,zorder=3)
for k,col in [(mid,navy),(at,red),(air,rust)]:
    mark(c,k,col,.7)
def rotcall(x,tx,ty,title,sub,col,ha,al):
    call(c,x,rotation[x-771],tx,ty,title,sub,col,ha,al)
rotcall(start,860,45,"Frame 868","10% crossing",violet,"right","above")
rotcall(mid,884,77,"Frame 891","50% crossing",navy,"right","above")
rotcall(at,905,27,"Frame 900","60% complete",red,"left","below")
rotcall(end,931,63,"Frame 925","90% crossing",violet,"left","below")
note(55,1081,"04    Rise against the clouds",17,ink,"bold")
note(465,1081,"Pixels from frame 868",13,muted)
key(686,1081,teal,"Frame center")
key(894,1081,navy,"Dark patch")
key(1082,1081,purple,"Arms")
key(1208,1081,rust,"Ring center")
d=chart(xx,1112,ww,190,(840,960),(-1.6,9.4),[0,2,4,6,8],
        [840,850,860,868,880,891,900,910,925,935,947,960],shade=True)
zero(d)
for k,col in [(mid,navy),(at,red),(air,rust)]:
    mark(d,k,col,.7)
for j,color in [(3,rust),(2,purple),(1,navy),(0,teal)]:
    d.plot(f,px[j],color=color,lw=(2.55 if j==0 else 2.05),zorder=3)
    point(d,at,px[j][at-771],color,7.5)
    point(d,end,px[j][end-771],color,7.5)
d.annotate("Frame 900",xy=(at,4.35),xytext=(887.5,6.85),ha="right",va="center",weight="bold",fontsize=14.3,
    color=red,arrowprops=dict(arrowstyle="-",lw=1.4,color=red,shrinkB=4))
d.text(841,7.65,"At frame 925",fontsize=13,color=ink,weight="bold")
d.text(841,5.68,"Ring +7.52 px",fontsize=13.2,color=rust,weight="bold")
d.text(841,3.72,"Patch +2.64 px",fontsize=13.2,color=navy,weight="bold")
note(55,1361,"Leveling adds 4.53 px to the off-center ring’s rise. The same rotation moves a fixed point at the patch’s initial position up 0.12 px.",13.2,muted)
rule(1393)

# Audit the actual ten-interval speed series. The timestamp moves, the value does not.
note(55,1434,"05    The original speed averages appear 40 frames early",17,ink,"bold")
note(1381,1434,"40 FRAMES    /    1.33 s",13.2,red,"bold","right")
note(55,1474,"Each full average covers 100 frames. Dashed and solid curves show the same speeds at their plotted and centered times.",13.1,muted)
key(55,1515,slate,"As plotted",(0,(4,2)))
key(300,1515,navy,"Centered ground speed")
key(728,1515,rust,"Centered airspeed")
note(1380,1515,"Horizontal speed in knots",12.4,muted,"normal","right")
full=(old["mean_end"]-old["mean_start"])==100
for j,(kind,col,left,ran,yr,yt,xt) in enumerate([
    ("ground",navy,115,(655,810),(4,40),[10,20,30,40],[661,711,751,801]),
    ("air",rust,778,(831,986),(31,52),[35,40,45,50],[841,891,931,981])]):
    ax=chart(left,1548,584,138,ran,yr,yt,xt,shade=(j==1))
    vals=old["mean_"+kind+"_kt"]
    k=index(kind)
    first,center,minimum=old["label"][k],old["mean_center"][k],vals[k]
    for keyname,cl,style in [("label",slate,(0,(4,2))),("mean_center",col,"-")]:
        ax.plot(old[keyname][full],vals[full],c=cl,ls=style,lw=2.65,zorder=4)
        x=old[keyname][k]
        point(ax,x,minimum,cl,10)
        ax.vlines(x,yr[0],minimum,color=cl,linewidth=1.3,linestyle=":")
    arrow=yr[0]+.74*(yr[1]-yr[0])
    ax.annotate("",(center,arrow),(first,arrow),arrowprops=dict(arrowstyle="-|>",color=ink,lw=1.6))
    ax.text((center+first)/2,arrow+.065*(yr[1]-yr[0]),f"{first:.0f} to {center:.0f}",ha="center",
            fontsize=12.7,weight="bold",color=ink)
note(55,1747,"The airspeed average plotted at frame 891 covers frames 881–981. Its center is frame 931, six frames after the 90% crossing.",13,ink,"bold")
note(55,1792,"Frame 1 begins at 0 s. Model timing is approximate. Interpolated inputs give one-frame estimates. There is no synchronized radar record here.",11.9,muted)
note(55,1827,"Sources    •    Peings & von Rennenkampff, Fig. 6 and speed code    /    GIMBAL.wmv, five-frame median axis and projected leveling",11.9,muted)
fig.savefig(out/"GimbalTiming.png",dpi=200)
fig.savefig(out/"GimbalTiming.pdf",metadata={"CreationDate":None,"ModDate":None,"Title":"Gimbal — rise, rotation and reversal"})
plt.close(fig)
