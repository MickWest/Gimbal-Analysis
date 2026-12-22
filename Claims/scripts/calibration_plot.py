"""Render the integration and threshold tests from the checked tables."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from panorama_rise import load
ink='#152f43'; blue='#164fb4'; teal='#00796d'; rust='#b64125'; muted='#496275'; grid='#d7e3ea'
plt.rcParams.update({'axes.spines.top':False,'axes.spines.bottom':False,'axes.spines.right':False,
                     'axes.spines.left':False,'xtick.color':muted,'ytick.color':muted,
                     'axes.axisbelow':True,'pdf.fonttype':42,'font.size':11})
def note(f,x,y,t,z=11,c=ink,b=False,ha='left'):
    f.text(x,y,t,fontsize=z,va='center',ha=ha,color=c,weight='bold' if b else 'normal')
def publish(f,name):
    out=Path('out')
    out.mkdir(exist_ok=True)
    f.savefig(out/(name+'.png'),dpi=165)
    f.savefig(out/(name+'.pdf'),metadata={'CreationDate':None,'ModDate':None})
def plots():
    q=load('cal-integrals')
    f=plt.figure(figsize=(14,10))
    note(f,.055,.955,'Does the horizon bar predict the altitude readout?',23,b=True)
    note(f,.055,.914,'The signed integral would rise as the filming jet climbs. The highlighted samples reverse that ordering in both recordings.',12,muted)
    for i,name in enumerate(['GIMBAL','GOFAST']):
        z=q[q['video']==name]; x=z['frame']
        left=[.093,.579][i]
        note(f,left,.851,('GIMBAL','GO FAST')[i],15,b=True)
        note(f,left+.38,.851,('14 altitude switches','17 altitude switches')[i],11,muted,ha='right')
        frames=[np.array([207,915]),np.array([636,732])][i]
        for j,(bottom,height) in enumerate([(.641,.175),(.37,.184),(.145,.123)]):
            a=f.add_axes([left,bottom,.38,height])
            a.set_xlim(1,1031)
            a.set_xticks([1,200,400,600,800,1000])
            a.grid(color=grid,lw=.7)
            a.tick_params(length=0,pad=6,labelsize=10)
            if j!=2:a.set_xticklabels([])
            else:a.set_xlabel('WMV frame',color=muted,labelpad=8)
            if j==0:
                note(f,left,bottom+height+.003,'Bar above circle (pixels)',11,blue,True)
                a.set_ylim(-3.95,2.7)
                a.axhline(0,color='#7793a2',lw=1)
                a.plot(x,z['offset'],lw=2.1,color=blue)
                a.scatter(x[::21],z['chart'][::21],s=19,edgecolors=ink,facecolors='none',zorder=4,lw=.9)
            else:
                for k in frames:a.axvline(k,ls='--',c=rust,lw=1,alpha=.55)
                if j==1:
                    note(f,left,bottom+height+.021,'Integrated change (pixel-seconds)',11,teal,True)
                    a.set_ylim([(-33,5),(-5,43)][i])
                    y=z['time']
                    a.axhline(0,color='#7793a2',lw=1)
                    a.plot(x,y,color=teal,lw=2.2)
                    for ix,k in enumerate(frames):
                        dx,dy=[[(-40,-39),(-135,4)],[(-106,-23),(13,-29)]][i][ix]
                        a.annotate(f'{k}   {y[k-1]:+.2f}'.replace('-','−'),(k,y[k-1]),xytext=(dx,dy),textcoords='offset points',
                               arrowprops=dict(arrowstyle='-',color=rust),color=rust,weight='bold',fontsize=10)
                else:
                    note(f,left,bottom+height+.02,'Displayed altitude (feet)',11,ink,True)
                    a.set_ylim(24997,25013)
                    a.set_yticks([25000,25010],['25,000','25,010'])
                    y=z['clean_ft']
                    keep=y>0
                    a.step(x[keep],y[keep],where='post',color=ink,lw=1.45)
                    for ix,k in enumerate(frames):
                        a.text(864 if (i,ix)==(1,1) else (k+24 if (i,ix)!=(1,0) else k-24),25005,str(k),color=rust,
                              weight='bold',ha='left' if (i,ix)!=(1,0) else 'right',va='center',fontsize=10,bbox=dict(facecolor='white',pad=1.,edgecolor='none'))
                a.scatter(frames,y[frames-1],s=54,color=rust,edgecolors='white',zorder=5)
    note(f,.055,.062,'Blue    /    31-frame mean from each WMV. Open circles sample Zaine’s graph. Green    /    Negative area under the blue curve, starting at zero.',10.5,muted)
    note(f,.055,.031,'Frame 1 is the first decoded picture. A switch between adjacent ten-foot readings can happen at a single boundary. No pixel-to-feet scale is assumed.',10.5,muted)
    publish(f,'BarCalibration')
if __name__=='__main__':plots()
