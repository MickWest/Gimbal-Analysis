"""Compare direct centroid travel across all 216 unrefitted combinations."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from pathlib import Path
out=Path("out")
out.mkdir(exist_ok=True)
q=np.genfromtxt("data/rise-control.csv",names=True,delimiter=",",dtype=None,encoding="utf8")
assert len(q)==216
delta=np.hypot(q["direct_left"],q["direct_up"])-np.hypot(q["predicted_left"],q["predicted_up"])
labels=['Projected aircraft up','Bank plus pitch','Display bank only','Cloud streaks']
colors=['#00756e','#2954b4','#99531c','#8151a1']
ink='#132f43'
dim='#4a6374'
plt.rcParams.update({'font.family':'DejaVu Sans'})
fig=plt.figure(figsize=(15,8.35))
def text(x,y,s,size,c=ink,bold=False):
    fig.text(x,y,s,ha='left',va='center',fontsize=size,color=c,fontweight='bold' if bold else 'normal')
text(.04,.949,'GIMBAL    /    RISE TEST     •     FIXED 30 NM EXAMPLE',13,'#00756e',True)
text(.04,.875,'The level jet misses in opposite directions on either side of the turn',24,ink,True)
text(.04,.811,'Measured displacement of the dark centroid against the clouds minus predicted displacement, in original pixels',15,dim)
ax=fig.add_axes([.081,.247,.884,.457])
ax.set_xlim(-.52,2.52)
ax.set_ylim(-12.1,12.1)
ax.set_yticks(np.arange(-12,13,4))
ax.set_xticks([0,1,2],['Before   /   811–868','Main rotation   /   868–925','After   /   925–982'])
ax.tick_params(axis='both',labelsize=13,length=0,pad=9,colors=ink)
for s in ax.spines.values():s.set_visible(False)
ax.set_axisbelow(True)
ax.grid(axis='y',color='#d9e2e7',lw=1)
ax.axhline(0,color='#48616d',lw=1.5)
ax.axvspan(.5,1.5,color='#f1f5f8',zorder=-3)
for i,n in enumerate([811,868,925]):
    for j,name in enumerate(['projected','additive','bank','streak']):
        ids=(q['method']==name)&(np.abs(q['first']-n)<=5)
        x=i+.22*(j-1.5)
        xx=x+.048*(q['first'][ids]-n)/5+.009*(q['crop'][ids]-3.5)
        ax.scatter(xx,delta[ids],s=39,color=colors[j],alpha=.79,edgecolor='white',linewidth=.55,zorder=4)
        y=np.median(delta[ids])
        ax.plot([x-.084,x+.084],[y,y],lw=2.7,color=ink,zorder=5)
legend=[Line2D([],[],color=c,marker='o',markersize=8,ls='none') for c in colors]
legend.append(Line2D([],[],color=ink,lw=2.7))
fig.legend(legend,labels+['Median'],loc='lower center',bbox_to_anchor=(.51,.715),frameon=False,ncol=5,
           columnspacing=1.8,handletextpad=.45,fontsize=13,labelcolor=ink)
text(.04,.133,'Above zero, the image travels farther than the model predicts. Below zero, it travels less.',15,ink,True)
text(.04,.078,'Travel is the straight-line distance between endpoints, combining horizontal and vertical motion. Each group uses six overlapping',13,dim)
text(.04,.042,'cloud crops and three window placements (listed frames and ±5 frames). The 216 comparisons share footage.',13,dim)
fig.savefig(out/'RiseControl.png',dpi=160)
