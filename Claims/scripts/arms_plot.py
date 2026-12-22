"""Plot the signed bar gap, raw arm measurements and cloud-relative comparison."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from arms import decode, names, O
ink='#142f44'
sub='#455f72'
grid='#dce5eb'
blue='#1249bc'
red='#b93827'
teal='#007865'
gold='#a86209'
purple='#844297'
plt.rcParams.update({'font.size':11,'text.color':ink,'axes.labelcolor':ink,'xtick.color':sub,
    'ytick.color':sub,'axes.spines.top':False,'axes.spines.right':False,
    'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True,
    'font.family':'DejaVu Sans','pdf.fonttype':42})
def get(s):return np.genfromtxt('data/arms-'+s+'.csv',names=True,dtype=None,delimiter=',',encoding='utf8')
def save(f,name):
    for fmt in ['png','pdf']:
        opts=dict(metadata={'CreationDate':None,'ModDate':None}) if fmt=='pdf' else {}
        f.savefig(O/(name+'.'+fmt),dpi=160,facecolor='white',**opts)
    plt.close(f)
def base(ax):
    ax.tick_params(length=0,pad=6)
    ax.grid(True,color=grid,linewidth=.75)
    ax.set_xlim(1,1031)
    ax.set_xticks([1,100,200,300,400,500,600,700,800,900,1000])
    ax.axhline(0,lw=.9,c='#8fa0ae')
def label(f,x,y,text,size=11,c=ink,b=False,ha='left'):
    f.text(x,y,text,fontsize=size,color=c,fontweight='bold' if b else 'normal',ha=ha,va='center')
def sym(a):return ('+' if a>0 else '')+f'{a:.2f}'.replace('-','−')
def original():
    f=plt.figure(figsize=(14,10))
    label(f,.065,.959,'What moves relative to the aircraft symbol?',23,b=True)
    label(f,.065,.919,'A positive offset puts the horizon bar above the circle. Both measurements come from the display graphics.',12,sub)
    lab=[('•   Individual frames',sub),('━   Centered 31-frame mean',blue),('○   Zaine’s blue curve, sampled',ink),('━   Displayed bank, right axis',red)]
    for x,(s,c) in zip([.065,.248,.49,.742],lab):label(f,x,.875,s,11,c,True)
    series,stats=get('video'),get('summary')
    for i,n in enumerate(names):
        t=series[series['video']==n]
        g=t['accepted']==1
        s=stats[i]
        y=[.534,.162][i]
        ax=f.add_axes([.09,y,.817,.255])
        base(ax)
        ax.set_ylim([(-1.24,2.38),(-3.7,.83)][i])
        ax.set_ylabel('Bar above circle (px)',color=blue,labelpad=11)
        label(f,.067,y+.29,['GIMBAL','GO FAST'][i],15,b=True)
        label(f,.201,y+.29,f"{s['accepted']:,} of 1,031 accepted     •     RMS difference from Zaine’s trace   {s['chart_rmse']:.3f} px",11,sub)
        if i==0:ax.axvspan(868,925,color='#efe4fa',zorder=0)
        x=t['frame']
        ax.scatter(x[g],t['raw_offset'][g],s=5,c='#8295a1',alpha=.6,linewidths=0)
        ax.plot(x,t['centered_offset'],color=blue,lw=2.3)
        ax.scatter(x[::17],t['chart_offset'][::17],s=24,facecolors='none',edgecolors=ink,lw=.95,zorder=4)
        other=ax.twinx()
        other.set_ylim([(-40.45,-21.65),(-23.4,4.05)][i])
        other.plot(x,np.where(g,t['bank_deg'],np.nan),color=red,lw=1.4)
        other.set_ylabel('Bank (°)',color=red,labelpad=12)
        other.tick_params(length=0,pad=7,colors=red)
        for k,dx,dy in ([('max',-111,2),('min',-143,14)] if i==0 else [('min',-138,17)]):
            u=s[k+'_frame']
            v=s[k+'_px']
            ax.annotate(f'{u}   {sym(v)} px',(u,v),xytext=(dx,dy),textcoords='offset points',
               fontsize=10,color=blue,weight='bold',arrowprops=dict(arrowstyle='-',color=blue),
               bbox=dict(fc='white',ec='none',alpha=.89,pad=1.6))
        if i:ax.set_xlabel('WMV frame   •   First decoded frame = 1',labelpad=10)
    label(f,.065,.061,'Shading marks Gimbal frames 868–925, the main image rotation. Bank and offset have different scales.',11,sub)
    label(f,.065,.033,'Open circles are digitized from Zaine’s graph. Its horizontal axis starts at zero. Independent quality cuts retain different frames.',10,sub)
    save(f,'BarOffset')
def detail():
    f=plt.figure(figsize=(14,10.5))
    label(f,.06,.956,'The bars move down relative to the circle',23,b=True)
    label(f,.06,.915,'GIMBAL    /    Two video frames, leveled on the bar and enlarged. The dashed line goes through the circle.',12,sub)
    raw=decode('GIMBAL')
    stats=get('summary')[0]
    t=get('turn')
    cx,cy=stats['circle_x'],stats['circle_y']
    for j,frame in enumerate([868,925]):
        r=t[t['frame']==frame][0]
        x=.06+j*.455
        label(f,x,.872,f"Frame {frame}     {sym(r['offset'])} px",13,blue,True)
        a=f.add_axes([x,.728,.425,.129])
        # Native image sampled along the fitted arm and its normal. No scaling
        # of the offset relative to image content in these two cutouts.
        import cv2 as cv
        yy,xx=np.mgrid[-14:14:.125,-60:60:.125].astype('float32')
        b=-np.deg2rad(r['bank'])
        c,s=np.cos(b),np.sin(b)
        patch=cv.remap(raw[frame-1],(cx+c*xx-s*yy).astype('float32'),
                    (cy+s*xx+c*yy).astype('float32'),cv.INTER_LINEAR)
        a.imshow(patch,cmap='gray',vmin=0,vmax=225,extent=(-60,60,-14,14),interpolation='nearest')
        a.axhline(0,ls=(0,(5,4)),color='#22dfed',lw=1.25)
        a.axis('off')
    def panel(y,lo,hi):
        a=f.add_axes([.09,y,.825,.202])
        base(a)
        a.set_xlim(811,982)
        a.set_xticks([811,830,850,868,891,905,925,953,970,982])
        a.set_ylim(lo,hi)
        a.axvspan(868,925,color='#f1e9fa',zorder=0)
        return a
    label(f,.06,.688,'01    On the display',14,b=True)
    label(f,.353,.688,'One measurement per frame',11,sub)
    label(f,.68,.688,'━   Centered mean',11,blue,b=True)
    a=panel(.445,-1.36,2.55)
    a.plot(t['frame'],t['offset'],color='#819aa9',lw=1,marker='.',markersize=3)
    a.plot(t['frame'],t['smooth'],color=blue,lw=2.3)
    a.set_ylabel('Bar above circle (px)',labelpad=10)
    a.annotate('Zero between 917 and 918',(917.5,0),xytext=(877,-.89),
              arrowprops=dict(arrowstyle='->',color=ink),fontsize=10.5,weight='bold')
    a.text(815,-.92,'Altitude readout stays at 25,010 ft',fontsize=10.5,color=sub)
    label(f,.06,.373,'02    Against the registered clouds',14,b=True)
    label(f,.52,.373,'From frame 868 to 925',11,sub)
    a=panel(.112,-4.5,10.4)
    for i,(key,title,color) in enumerate([('circle','Circle',blue),('arms','Bars',teal),('pivot','Pivot',gold),('object','Dark center',ink)]):
        y=t[key]
        a.plot(t['frame'],y,color=color,lw=[2.,1.9,1.25,1.65][i],ls='--' if i==2 else '-')
        a.scatter([925],[y[114]],s=32,color=color,zorder=4,edgecolors='white',linewidths=.8)
        label(f,[.064,.254,.437,.63][i],.336,title+'   '+sym(y[114])+' px',11,color,True)
    a.set_ylabel('Up from frame 868 (px)',labelpad=7)
    a.set_xlabel('WMV frame   •   Shading marks the main rotation',labelpad=8)
    label(f,.06,.021,'Projected aircraft up, original cloud registration. The bars lose 2.15 px relative to the circle here. The independent line fit above gives 2.20 px.',10.4,sub)
    save(f,'BarTurn')
def matches():
    import cv2 as cv
    series,stats=get('video'),get('summary')
    f=plt.figure(figsize=(13,7.4))
    label(f,.06,.938,'Almost identical bank, different bar heights',22,b=True)
    label(f,.06,.878,'The cyan line passes through the circle. Each strip is rotated to put the bar horizontal, at the same scale.',11.6,sub)
    for i,name in enumerate(names):
        frames=decode(name)
        t=series[series['video']==name]
        t=t[t['accepted']==1]
        bank=t['bank_deg']
        h=t['raw_offset']
        k,m=np.where(abs(bank[:,None]-bank[None,:])<.01)
        which=np.argmax(h[k]-h[m])
        pair=sorted([k[which],m[which]])
        y=[.532,.177][i]
        cx,cy=stats[i]['circle_x'],stats[i]['circle_y']
        label(f,.06,y+.253,('GIMBAL','GO FAST')[i]+'     /     '+f'{abs(np.diff(h[pair])[0]):.2f} px change in offset',13.5,ink,True)
        for j,m in enumerate(pair):
            x=.06+j*.45
            frame=t['frame'][m]
            label(f,x,y+.198,f'Frame {frame}     Bank {bank[m]:.3f}°     Offset {sym(h[m])} px',11.4,blue,True)
            a=f.add_axes([x,y,.425,.17])
            yy,xx=np.mgrid[-12:12:.125,-55:55:.125].astype('float32')
            b=-np.deg2rad(bank[m])
            c,s=np.cos(b),np.sin(b)
            crop=cv.remap(frames[frame-1],(cx+c*xx-s*yy).astype('float32'),
                    (cy+s*xx+c*yy).astype('float32'),cv.INTER_LINEAR)
            a.imshow(crop,cmap='gray',vmin=0,vmax=225,extent=(-55,55,-12,12),interpolation='nearest')
            a.axhline(0,ls=(0,(5,4)),color='#22dfed',lw=1.25)
            a.axis('off')
        del frames
    label(f,.06,.105,'Selection rule    /    Largest raw offset difference among accepted pairs whose fitted angles agree within 0.01°.',10.6,sub)
    label(f,.06,.062,'The decimal places document pair selection. They do not imply 0.01° accuracy in the aircraft’s physical bank.',10.6,sub)
    save(f,'BarPairs')

if __name__=='__main__':
    original()
    detail()
    matches()
