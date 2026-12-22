"""S13. Plot continuous target trajectories against cloud template measurements."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
out=Path('out')
out.mkdir(exist_ok=True)
def load(key):return np.genfromtxt('data/three-'+key+'.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
def subset(data,n):return data[data['model']==n]
t=load('timeline')
scores=load('fits')
navy='#132d41'
muted='#485f70'
grid='#dbe3e9'
green='#007861'
orange='#c25716'
blue='#2656ae'
purple='#853e92'
styles={'S08':(orange,'--','Published rays'),'jet_level':(blue,':','Level jet'),
        'near_jerk':(purple,'-.','Refitted near path'),'jet_arch':(green,'-','Jet with 5.6 ft rise and return')}
plt.rcParams.update({'text.color':navy,'xtick.color':muted,'ytick.color':muted,
  'axes.labelcolor':navy,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
  'axes.spines.bottom':False,'axes.axisbelow':True,'pdf.fonttype':42,'font.size':11})
fig=plt.figure(figsize=(15,12))
def label(x,y,s,c=navy,size=11,b=False,ha='left'):
    fig.text(x,y,s,ha=ha,va='center',color=c,fontsize=size,fontweight='bold' if b else 'normal')
label(.058,.962,'Can one straight jet track fit all three intervals?',size=24,b=True)
label(.058,.925,'Cloud-relative motion in the Gimbal WMV    /    One trajectory per model. Each panel starts with a fresh cloud patch and zero displacement.',muted,12)
for x,s,c in [(.058,'●   Video',navy),(.19,'···   Level jet',blue),(.344,'━   Jet with 5.6 ft rise and return',green),(.632,'– ·   Refitted near path',purple),(.844,'– –   Published rays',orange)]:
    label(x,.884,s,c,11.4,True)
for k,start in enumerate([811,868,925]):
    left=.084+.306*k
    label(left+.135,.835,['Before','During rotation','After'][k]+f'     /     {start}–{start+57}',size=13,b=True,ha='center')
    for i,(bottom,yl,limits) in enumerate([(.643,'Left (px)',(-5,135)),(.425,'Up (px)',(-2,8.5)),(.208,'Left error (px)',(-17,17))]):
        a=fig.add_axes([left,bottom,.267,.166])
        if k==1:a.set_facecolor('#f6f9fc')
        a.set_xlim(start,start+57.9)
        a.set_ylim(limits)
        a.set_xticks([start,start+15,start+30,start+45,start+57])
        if i==0:a.set_yticks([0,30,60,90,120])
        if i==1:a.set_yticks([-2,0,2,4,6,8])
        a.tick_params(length=0,pad=5,labelsize=10)
        a.grid(True,color=grid,lw=.7)
        a.axhline(0,color='#748b9b',lw=1)
        if k==0:a.set_ylabel(yl,labelpad=7,weight='bold')
        for n,(c,ls,desc) in styles.items():
            r=t[(t['model']==n)&(t['first']==start)]
            assert len(r)==57
            v='up' if i==1 else 'left'
            x=np.r_[start,r['frame']]
            obs=np.r_[0,r[v]]
            y=np.r_[0,r['model_'+v]]
            if i==2:y-=obs
            a.plot(x,y,color=c,lw=2.1 if n=='jet_arch' else 1.85,ls=ls)
            a.scatter(x[-1],y[-1],s=22,facecolor=c,edgecolor='white',linewidth=.5,clip_on=False,zorder=5)
        if i<2:
            a.plot(x,obs,color=navy,lw=1.05,marker='.',ms=3.6,zorder=6)
        if i==2:a.set_xlabel('WMV frame',labelpad=7)
label(.06,.136,'Error in pixels',size=12,b=True)
for j,n in enumerate(['jet_level','jet_arch','near_jerk','S08']):
    r=subset(scores,n)[0]
    x=[.338,.538,.751,.914][j]
    label(x,.136,['Level jet','Small rise and return','Refitted near','Published rays'][j],styles[n][0],11.2,True,'center')
    for y,v in [(.105,r['max_2d']),(.079,r['frames_rms_2d'])]:label(x,y,f'{v:.2f}',size=12,ha='center')
label(.06,.105,'Worst of three endpoints, 2D')
label(.06,.079,'RMS over 171 frames, 2D')
label(.06,.033,'Left error = model minus video. The published near and far paths use the same rays. All fitted curves minimize the worst 2D endpoint error.',muted,10.9)
for fmt in ['png','pdf']:
    opts=dict(metadata={'CreationDate':None,'ModDate':None}) if fmt=='pdf' else {}
    fig.savefig(out/('ThreeIntervals.'+fmt),dpi=160,facecolor='white',**opts)
