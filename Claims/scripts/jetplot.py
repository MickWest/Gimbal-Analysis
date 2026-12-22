"""Make the frame and time-series comparison from the WMV and measured tables."""
import cv2 as cv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np
from jet import A,B,obs,total,table,OUT
from redline import center,decode

f=decode()[B]
r=obs[B]
patch=np.array([r["patch_native_x"],r["patch_native_y"]])
m=cv.getRotationMatrix2D(tuple(center),r["roll_ccw"],1)
# Output axes are panorama displacement from the patch at A. The observed patch
# at B is the anchor for the actual image. Synthetic endpoints use the same axes.
m[:,2]+=np.array([180+total[0],115-total[1]])-m@np.r_[patch,1.]
field=cv.warpAffine(f,m,(278,230))
data=np.genfromtxt("data/jet-timeline.csv",delimiter=",",names=True)
models=table("jet-climbs")
ink="#112f40"; gray="#4b6373"; blue="#1767ac"; orange="#d66b21"; teal="#068475"
fig=plt.figure(figsize=(14,7.7),facecolor="white")
fig.text(.042,.932,"Could a level jet produce the apparent rise?",weight="bold",size=23,color=ink)
fig.text(.043,.876,"GIMBAL   /   WMV frames 867–924    •    1.90 seconds    •    30 NM, 350 kt, 15,000 ft cloud layer",size=13,color=gray)
ax=fig.add_axes([.042,.193,.445,.637])
ax.imshow(field,cmap="gray",vmin=0,vmax=185,extent=(-180.5,97.5,-114.5,115.5))
ax.set_axis_off()
ax.text(-172,102,"Frame 924 in cloud coordinates",color="white",fontsize=12,weight="bold",va="center")
for index,lab in [(3,"10° climb"),(2,"5° climb"),(0,"Level")]:
    x,y=[float(models[index][k]) for k in ("right_px","up_px")]
    c="#ffae63" if index else "#53f8cb"
    ax.add_patch(Circle((x,y),12,color=c,lw=1.9,fill=False))
    ax.plot([x+12,x+32],[y,y],lw=1.5,color=c)
    box=dict(facecolor="#12202b",alpha=.86,edgecolor="none",pad=3)
    ax.text(x+35,y,lab+f"   +{y:.1f} px",color=c,weight="bold",fontsize=11,va="center",bbox=box)
ax.text(-172,-38,"The dark patch is inside the level ring.",color="white",fontsize=11,bbox=box)
ax.text(-172,-99,"All rings use the observed leftward shift.",color="white",fontsize=10,bbox=box)
ax=fig.add_axes([.552,.254,.405,.50])
ax.set_title("Measured rise against the clouds",size=16,weight="bold",loc="left",pad=19,color=ink)
for key,label,c,lw in [("direct_up","Direct cloud match","#95a8ba",1.4),
                         ("observed_up","Panorama",blue,2.15),
                         ("level_up","Level jet",teal,2.6)]:
    ax.plot(data["sec"],data[key],color=c,linewidth=lw,label=label)
ax.set_xlim(0,1.95);ax.set_ylim(-1.15,4.0)
ax.set_xticks([0,.5,1,1.5,1.9019],["0","0.5","1","1.5","1.90"])
ax.set_yticks([-1,0,1,2,3,4])
ax.set_xlabel("Seconds from frame 867",color=gray,fontsize=12)
ax.set_ylabel("Native pixels upward",color=gray,fontsize=12)
ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=8,colors=gray,labelsize=11)
ax.grid(axis="y",c="#dce6eb")
ax.legend(loc="upper left",fontsize=10,borderaxespad=0,frameon=False,labelcolor=ink)
fig.text(.043,.123,"The patch rose 2.64 pixels. The level jet predicts 2.55 pixels, including cloud parallax.",size=15,color=ink,weight="bold")
fig.text(.043,.068,"The assumed layer height, wind, speed and heading matter. This comparison tests the turn interval alone.",size=12,color=gray)
fig.savefig(OUT/"JetTest.png",dpi=120)
