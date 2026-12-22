"""Draw the observations, separately from the physical trajectory and velocity plots."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from panorama_rise import montage, native, cloud_profiles
from redline import out, decode, poses, cv
from panorama_rise import load

rows,images=montage()
native_rows=native()
profiles=cloud_profiles()
def col(rs,k):
    return np.array([r[k] for r in rs])
def data(key): return col([r for r in native_rows if r["method"]=="projected"],key)
def edit(key): return col(rows,key)
f=data("frame")
z=edit("approx_frame")
ink,mut,grid="#112e44","#435e73","#d6e1e7"
blue,ring,teal,red,purple="#174eac","#914071","#007769","#b02b38","#5a42ad"
gold,shade="#855405","#fff0c9"
plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42})
W,H=1400,1500
def label(x,y,s,sz=14,c=ink,bold=False,ha="left"):
    fig.text(x/W,1-y/H,s,va="center",fontsize=sz,color=c,weight="bold" if bold else "normal",ha=ha)
def box(x,y,w,h,c):
    fig.add_artist(Rectangle((x/W,1-(y+h)/H),w/W,h/H,fc=c,ec="none",zorder=-2))
def key(x,y,s,c,ls="-"):
    fig.add_artist(Line2D([x/W,(x+36)/W],[1-y/H]*2,lw=2.9,color=c,ls=ls))
    label(x+47,y,s,13,c,True)
def axis(x,y,w,h):
    a=fig.add_axes([x/W,1-(y+h)/H,w/W,h/H])
    a.tick_params(length=0,labelsize=12.5,pad=7,colors=mut)
    for spine in a.spines.values():spine.set_visible(False)
    a.set_axisbelow(True)
    a.grid(axis="y",color=grid,lw=.9)
    return a
def series(y,h,lim,ticks,show=False):
    a=axis(103,y,1210,h)
    a.set_xlim(771,1017)
    a.set_ylim(*lim)
    a.set_yticks(ticks)
    a.axvspan(868,925,color=shade,lw=0,zorder=-1)
    for x in [831,868,891,900,925,996]:
        a.axvline(x,color=red if x==900 else "#a5b2be",ls=(0,(4,4)),lw=1.2,alpha=.88,zorder=1)
    a.set_xticks([771,807,831,850,868,891,900,925,950,975,996,1017] if show else [])
    return a
def dot(a,x,y,c):
    a.plot(x,y,"o",ms=8,mec="white",mew=1.2,color=c,zorder=6,clip_on=False)
def tag(a,x,y,tx,ty,s,c,ha="center"):
    a.annotate(s,(x,y),xytext=(tx,ty),color=c,ha=ha,va="center",weight="bold",fontsize=12.8,
        arrowprops=dict(arrowstyle="-",color=c,lw=1.3,shrinkB=4),zorder=7,
        bbox=dict(fc="white",ec="none",alpha=.94,pad=1.1))
    dot(a,x,y,c)
def export(name):
    fig.savefig(out/(name+".png"),dpi=155)
    fig.savefig(out/(name+".pdf"),metadata=dict(CreationDate=None,ModDate=None,Title=name))
    plt.close(fig)
fig=plt.figure(figsize=(W/100,H/100),facecolor="white")
label(53,39,"GIMBAL    /    THE RED-LINE PANORAMA",14,blue,True)
label(1346,39,"FRAMES 771–1017",13,mut,True,"right")
label(52,94,"When do the aircraft symbol and black shape rise?",26,ink,True)
label(54,144,"The center tile is frame 831. The upright copies to its left come later. Follow the moving tile in the graphs below.",14.8,mut)
# Exact rows of the supplied montage. The only extra horizontal guide is dashed cyan.
a=fig.add_axes([55/W,1-382/H,1290/W,191/H])
a.imshow(images[831][296:368,281:765],interpolation="nearest",aspect="auto",extent=(280.5,764.5,367.5,295.5))
a.set_axis_off()
for x1,x2 in [(282,341),(371,509),(534,641),(744,764)]:
    a.plot([x1,x2],[354.48454]*2,color="#6ee6fc",ls=(0,(4,3)),lw=1.35)
for x,s in [(355,"≈1017 & 996"),(520,"831"),(655,"807"),(693,"786"),(733,"765")]:
    label(55+(x-280.5)*1290/484,400,s,13,ink,True,"center")
label(55,443,"Red marks the original guide. Cyan extends the row of three black shapes on the right.",13.6,mut)
box(998,430,27,24,shade)
label(1035,443,"10–90% of the long rotation",13,gold,True)
box(55,474,1290,2,grid)
label(55,509,"01    Height in the supplied montage",17,ink,True)
key(615,509,"Ring center above red",ring)
key(950,509,"Black center above cyan",blue)
a=series(543,216,(-2.6,9.5),[-2,0,2,4,6,8],True)
a.axhline(0,lw=1.3,color=red,alpha=.8)
for k,c in [("patch_above_row",blue),("ring_above_red",ring)]:
    a.plot(z,edit(k),color=c,alpha=.24,lw=1.25)
    a.plot(z,edit(k+"_med7"),color=c,lw=2.85)
def ec(x,k):return float(np.interp(x,z,edit(k+"_med7")))
tag(a,831,ec(831,"patch_above_row"),802,3.55,"+0.8 px at 831",blue)
tag(a,868,ec(868,"patch_above_row"),853,6.6,"+2.8 px at 868",blue)
tag(a,900,ec(900,"ring_above_red"),918,-1.25,"Ring +2.7 px at 900",ring)
tag(a,925,ec(925,"ring_above_red"),918,8.1,"+5.3 px at 925",ring)
label(55,817,"02    Angle of the black shape in the original video",17,ink,True)
label(1345,817,"Degrees counterclockwise from horizontal",13,mut,False,"right")
a=series(851,142,(-55,82),[-40,0,40,80])
a.plot(f,data("angle_ccw"),color=purple,lw=2.7)
for frame,tx,ty,s in [(868,854,25,"868   ·   10%"),(891,885,57,"891   ·   50%"),(925,941,-6,"925   ·   90%")]:
    tag(a,frame,data("angle_ccw")[frame-771],tx,ty,s,purple)
tag(a,900,data("angle_ccw")[900-771],900,-34,"900   ·   60%",red)
label(55,1030,"03    Rise against matched clouds",17,ink,True)
key(573,1030,"Ring center",ring)
key(820,1030,"Black center",blue)
key(1075,1030,"Frame center",teal,"--")
a=series(1064,207,(-4.4,10.5),[-4,-2,0,2,4,6,8,10],True)
a.axhline(0,color="#8a9eac",lw=1)
for k,c,ls in [("center",teal,"--"),("ring",ring,"-"),("patch",blue,"-")]:
    a.plot(f,data(k+"_up"),color=c,lw=2.35,ls=ls)
tag(a,925,7.5169,897,8.42,"+7.52 px",ring)
tag(a,925,2.639,942,-.55,"+2.64 px",blue)
a.text(774,8.7,"Native pixels from frame 868",color=mut,fontsize=13.2)
a.text(774,6.34,"4.53 px of the ring’s rise comes from leveling.",color=ring,weight="bold",fontsize=13)
label(710,1329,"Frame  •  first picture = 1",13,ink,True,"center")
box(55,1354,1290,2,grid)
label(55,1387,"Panel 1 uses edit pixels and centered seven-picture medians. The thin lines show individual measurements.",13.1,mut)
label(55,1424,"Panels 2 and 3 use the original WMV, a five-frame median angle and projected leveling. Frame alignment is approximate.",13.1,mut)
label(55,1461,"Heights describe positions in the picture. Physical altitude requires range and geometry. Montage credit  @ZaineMichael1.",12.8,mut)
export("PanoramaRise")
# Control plate. Keep display geometry separate from fit quality and sky orientation.
H=1700
fig=plt.figure(figsize=(W/100,H/100),facecolor="white")
label(53,38,"GIMBAL    /    ROTATION AND CLOUD CHECKS",14,blue,True)
label(1346,38,"FRAMES 868–925",13,mut,True,"right")
label(52,87,"How much rise can rotation explain?",26,ink,True)
label(54,135,"The aircraft symbol is 59 pixels above the pivot. The black shape starts less than 4 pixels from it.",15,mut)
box(55,175,1290,2,grid)
label(55,214,"01    Hold the frame center still, then apply the leveling rotation",17,ink,True)
label(55,254,"The leveling angle changes from 39.19° to 31.59°. Here each feature stays fixed at its frame 868 screen position.",13.2,mut)
a=axis(99,294,640,209)
a.set_xlim(868,925)
a.set_xticks([868,880,891,900,910,925])
a.set_ylim(-.45,5)
a.set_yticks([0,1,2,3,4,5])
for k,c in [("ring",ring),("patch",blue)]:
    s=data(k+"_rotation_only")
    a.plot(f,s,color=c,lw=3)
    dot(a,925,s[925-771],c)
a.text(869,4.34,"Pixels up from frame 868",fontsize=12.8,color=mut)
a.text(876,1,"Ring center",color=ring,weight="bold",fontsize=13)
a.text(913,.52,"Black center",color=blue,weight="bold",fontsize=13,ha="center")
label(815,307,"Change in pixels",13.6,mut,True)
label(1180,307,"Ring",13.6,ring,True,"right")
label(1330,307,"Black",13.6,blue,True,"right")
for j,(s,r,b) in enumerate([("Leveling alone","+4.53","+0.12"),("Frame center vs. clouds","+2.99","+2.99"),
                           ("Motion within frame","0.00","−0.47"),("Total against clouds","+7.52","+2.64")]):
    y=350+46*j
    label(815,y,s,13.5,ink,j==3)
    label(1180,y,r,14.3,ring,True,"right")
    label(1330,y,b,14.3,blue,True,"right")
box(815,464,520,1.5,grid)
box(55,552,1290,2,grid)
label(55,592,"02    Match cloud texture directly between frames 868 and 925",17,ink,True)
label(55,632,"Hold the black center at the same position in both views. Search for the best cloud match using only the cloud pixels.",13.2,mut)
p=[r for r in profiles if r["crop"]==1][:-1]
a=axis(107,689,642,207)
a.set_xlim(4,11)
a.set_xticks(np.arange(4,12),[str(k)+"°" for k in range(4,12)])
a.set_ylim(.57,.836)
a.set_yticks([.60,.65,.70,.75,.80])
a.axvline(7.60158,lw=1.4,color=mut,ls=(0,(4,3)))
for k,c in [("correlation",teal),("level_correlation",red)]:
    a.plot(col(p,"roll_change"),col(p,k),color=c,lw=2.7)
    best=max(p,key=lambda r:r[k])
    dot(a,best["roll_change"],best[k],c)
a.text(4.04,.812,"Cloud correlation",fontsize=12.7,color=mut)
a.text(8.90,.816,"0.800",fontsize=12.8,color=teal,weight="bold",ha="center")
a.text(6.61,.724,"0.753",fontsize=12.8,color=red,weight="bold",ha="center")
a.text(7.50,.591,"7.60° leveling change",fontsize=12.6,color=mut,ha="right")
label(428,950,"Trial change in roll between frames",13,mut,True,"center")
key(805,694,"Horizontal and vertical shifts allowed",teal)
label(805,730,"Best match at 8.9° with 4.0 px of rise.",13.5)
label(805,765,"The original 7.6° gives 2.6 px in this crop.",13.5)
key(805,822,"Horizontal shift only",red)
label(805,858,"Best match at 6.6° with zero rise imposed.",13.5)
label(805,909,"Allowing rise fits better in 3 of 4 tests with",13.3,mut)
label(805,940,"a separate cloud strip used for scoring.",13.3,mut)
# Visual check of the matched texture before any translation, with the same crop.
raw=decode()
pc=load("straight-centroids")
angles=poses("projected")
ref=profiles[-6]
for j,fr in enumerate([868,925]):
    i=fr-1
    xy=np.array([pc["x"][i],pc["y"][i]])
    m=cv.getRotationMatrix2D(tuple(xy),-angles[i,2],1)
    m[:,2]+=np.array([260,190])-xy
    view=cv.warpAffine(raw[i],m,(520,400))
    a=fig.add_axes([(56+j*656)/W,1-1250/H,630/W,258/H])
    a.imshow(view,cmap="gray",vmin=0,vmax=205,interpolation="nearest")
    a.set_xlim(85,445)
    a.set_ylim(332,171)
    a.set_axis_off()
    a.add_patch(Rectangle((154.5+ref['right']*j,246.5+round(ref['patch_up'])*j),150,75,
        edgecolor="#69ecd0",facecolor="none",lw=1.6))
    a.text(96,196,f"Frame {fr}",fontsize=13.5,color="white",weight="bold")
    a.axhline(246.5,color="white",ls=(0,(4,3)),lw=1.1,alpha=.86)
label(55,1281,"With the black centers aligned and the original leveling applied, the cloud box moves 102 px right and about 3 px down.",13.25,mut)
box(55,1308,1290,2,grid)
label(55,1348,"03    Extend the earlier trend of the black shape",17,ink,True)
a=axis(103,1391,644,183)
a.set_xlim(811,925)
a.set_ylim(-3.3,3.5)
a.set_xticks([811,831,850,868,891,900,925])
a.set_yticks([-2,0,2])
a.axvspan(868,925,color=shade,lw=0,zorder=-1)
a.plot(f,data("patch_up"),color=blue,lw=2.3)
sel=(f>=811)&(f<=868)
slope=np.polyfit(data("patch_left")[sel],data("patch_up")[sel],1)[0]
pred=slope*data("patch_left")
a.plot(f,pred,color=ink,ls=(0,(4,2)),lw=2.2)
for vec,c in [(data("patch_up"),blue),(pred,ink)]:dot(a,925,vec[925-771],c)
a.text(813,2.48,"Pixels up from frame 868",fontsize=12.8,color=mut)
key(806,1402,"Measured rise    +2.64 px",blue)
key(806,1444,"Earlier slope continued    +1.62 px",ink,"--")
label(806,1490,"Fit height against horizontal travel over",13.5)
label(806,1523,"frames 811–868. From 868 to 925, the black",13.5)
label(806,1556,"center gains 1.02 px beyond that trend.",13.5)
label(55,1637,"A 1.52° change in the assumed horizontal would flatten the 2.64 px rise over 99.4 px of sideways motion.",13.6,ink,True)
label(55,1671,"This is a sensitivity test. The clouds constrain relative motion but leave the absolute level and the source distance uncertain.",13,mut)
export("CloudCheck")
