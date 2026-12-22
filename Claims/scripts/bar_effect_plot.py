"""Read the stored profiles and show the geometric consequence of a hypothetical descent."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from bar_parallax import profile, load
from pathlib import Path

a=load('arms-video')[:1031]
q=load('bar-sensitivity')
z=profile(a,'centered_offset')
x=np.arange(811,983)
s=x-1
ink='#142f44'
muted='#425b70'
blue='#174eb1'
teal='#007362'
purple='#86418e'
fig=plt.figure(figsize=(12,8.3),facecolor='white')
def text(x,y,t,size=11,color=ink,bold=False):
    fig.text(x,y,t,fontsize=size,color=color,weight='bold' if bold else 'normal',va='center')
def panel(y,lim,ticks,yl):
    ax=fig.add_axes([.11,y,.81,.168])
    ax.set_xlim(811,982)
    ax.set_ylim(*lim)
    ax.set_yticks(ticks)
    ax.set_ylabel(yl,fontsize=10.5,color=ink)
    ax.set_xticks([811,830,850,868,891,900,918,925,953,982])
    ax.tick_params(length=0,pad=6,colors=muted,labelsize=9.5)
    ax.set_axisbelow(True)
    ax.axvspan(868,925,color='#f1eafa',zorder=0)
    ax.axhline(0,lw=1,c='#7c91a4')
    for edge in ax.spines.values():edge.set_visible(False)
    ax.grid(axis='y',color='#e1e8ed',lw=.8)
    return ax
text(.06,.95,'What if the filming jet changed height?',22,bold=True)
text(.06,.905,'Gimbal   /   The upper trace is measured. The lower two panels assume a three-foot descent to illustrate the effect.',11,muted)
text(.06,.852,'1    The bar moves from above the circle to below it',13,bold=True)
ax=panel(.65,(-1.4,2.5),[-1,0,1,2],'Bar above circle (px)')
ax.plot(x,a['raw_offset'][s],color='#adc1d8',lw=1.4)
ax.plot(x,a['centered_offset'][s],color=blue,lw=2.4)
ax.annotate('Zero crossing near frame 918',(917.5,0),xytext=(864,-.91),fontsize=10,
            arrowprops=dict(arrowstyle='->',color=ink),color=ink)
text(.06,.585,'2    The filming jet would descend, flatten out, then climb slightly',13,bold=True)
ax=panel(.38,(-3.48,.38),[-3,-2,-1,0],'Height change (ft)')
ax.plot(x,z[s]*3,c=ink,lw=2.3)
ax.text(817,-2.67,'Example only. The bar scale is unknown.',fontsize=10.5,color=muted)
text(.06,.313,'3    A nearer target would appear to move more against the clouds',13,bold=True)
ax=panel(.108,(-.45,4.9),[0,1,2,3,4],'Extra rise (px)')
for name,c,t in [('S08',purple,'Near   7.48 NM'),('jet_level',teal,'Far   25.45 NM')]:
    rows=q[(q['model']==name)&(q['mode']=='frozen')&(q['indicator']=='centered_offset')]
    def levels(drop):
        r=rows[rows['drop_ft']==drop][0]
        return np.cumsum([0.,r['before_up'],r['during_up'],r['after_up']])
    y=levels(3)-levels(0)
    ax.plot([811,868,925,982],y,'o-',lw=2.1,ms=6,c=c,clip_on=False)
    ax.text(819 if name=="S08" else 940,3.85 if name=="S08" else 1.32,t,weight='bold',c=c,fontsize=10.5)
ax.set_xlabel('WMV frame      /      Shading marks the main image rotation',fontsize=10.5,color=muted,labelpad=8)
text(.06,.021,'Bottom panel adds the three interval changes. Dots are modeled endpoints for fixed target paths. Lines connect them for clarity.',10,muted)
out=Path('out')
out.mkdir(exist_ok=True)
fig.savefig(out/'BarEffect.png',dpi=170)
