"""Plot the measured indicators, source samples and observer-height sensitivity."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from f18d import extract,analysis,reads,shots,quality,load,np,calc
from calibration_plot import note,publish,blue,teal,ink,muted,rust,grid

def frame(f,box,im,x1,x2,y1,y2):
    ax=f.add_axes(box,facecolor='black')
    ax.imshow(im[y1:y2,x1:x2,2],cmap='gray',vmin=0,vmax=245,
              extent=(x1-.5,x2-.5,y2-.5,y1-.5),interpolation='bilinear')
    ax.set_axis_off()
    return ax

def main(s,imgs,g,h,p,control,table):
    f=plt.figure(figsize=(13,11.6),facecolor='white')
    note(f,.053,.961,'The fastest climbs show a flashing horizon',21,ink,True)
    note(f,.053,.923,'Shot C    /    The horizontal arms disappear while the small circle and the large curved outline stay visible.',12,muted)
    for n,i in enumerate([111,115,120]):
        x=.053+n*.307
        ax=frame(f,[x,.683,.28,.216],imgs[i],488,798,252,491)
        if i!=115:
            ax.annotate('',xy=(643,288),xytext=(643,456),arrowprops=dict(arrowstyle='<->',color='#52fce5',lw=1.6))
            ax.text(652,375,'~171 px',ha='left',va='center',size=10,c='white',bbox=dict(facecolor=ink,edgecolor='none',pad=3))
            for x0,x1 in [(520,603),(685,766)]:
                ax.plot([x0,x1],[467,467],c='#52fce5',lw=1.5)
        note(f,x+.14,.660,f'Frame {i}    /    '+('arms visible' if i!=115 else 'arms absent'),11,ink,True,'center')
    note(f,.054,.611,'Two shots reach nearly the same gap',13,ink,True)
    note(f,.548,.611,'Eleven readings in two seconds',13,ink,True)
    ax=f.add_axes([.089,.408,.37,.166])
    for k,color in [('B',teal),('C',blue)]:
        d=s[k]; ok=d['mask']
        ax.scatter(d['t'][ok],d['norm'][ok],s=19,c=color,label='Shot '+k,zorder=4)
    ax.set(ylim=(113.3,117.4),xlim=(-.05,2.45),xlabel='Seconds from each cut',ylabel='Gap below circle (WMV px)')
    ax.grid(axis='y',color=grid)
    ax.legend(ncol=2,loc='lower right',fontsize=9,frameon=False)
    note(f,.052,.336,'Only accepted frames are plotted. Gaps recur about every 0.4 s.',10,muted)
    note(f,.052,.316,'The span between the outer ticks sets the relative scale.',10,muted)
    ax=f.add_axes([.592,.408,.362,.166])
    d=s['C'];a=d['a'];idx=np.arange(0,51,5)
    ax.plot(a,h-20320,color=blue,lw=2.8,label=f'{g:.3f}° per px fitted here')
    ax.plot(a,calc(d['norm'],d['v'],.05),color=rust,lw=2,ls='--',label='0.050° per px trial')
    ax.scatter(a[idx],d['alt'][idx]-20320,s=25,zorder=4,c=ink,label='Display minus 20,320 ft')
    ax.set(xlim=(108,160),ylim=(-12,271),ylabel='Climb (ft)',xlabel='Shot C frame',xticks=a[0:51:10])
    ax.grid(axis='y',color=grid)
    ax.legend(loc='upper left',fontsize=9,frameon=False)
    note(f,.548,.336,'The gap is almost constant. A constant climb predicts the later',10,muted)
    note(f,.548,.316,'readings just as well as integrating the measured gap.',10,muted)
    note(f,.052,.269,'Do the other shots agree?',14,ink,True)
    note(f,.052,.240,'The range spans ±10 ft from rounding the two endpoints. Terrain and speed errors could be larger.',10.5,muted)
    ax=f.add_axes([.245,.081,.688,.134])
    labels=[]
    for j,r in enumerate([table[n] for n in [0,3,1,2,5,6]]):
        i=5-j
        ax.plot([r['rounding_low'],r['rounding_high']],[i,i],c=muted,lw=2,solid_capstyle='round')
        ax.scatter(r['required_gain'],i,c=ink,s=35,zorder=4)
        labels.append(['A   radar    +110 ft','D   radar      +30 ft','B   radar, flashing   +290 ft',
                       'C   flashing   +250 ft','F   one step   +10 ft','G   one step   +10 ft'][j])
    ax.axvline(.05,color=rust,ls='--',lw=1.7)
    ax.axvline(g,color=blue,lw=1.7)
    ax.grid(axis='x',color=grid)
    ax.set(yticks=np.arange(5,-1,-1),yticklabels=labels,xlim=(-.002,.224),ylim=(-.6,5.6),
           xlabel='Degrees per WMV pixel required by each endpoint change, assuming a linear display and still air')
    ax.tick_params(axis='y',length=0,pad=10,labelsize=10)
    publish(f,'F18D')
    plt.close(f)

def transfer(s,imgs,g,h,p,control,table):
    f=plt.figure(figsize=(12,8.2),facecolor='white')
    note(f,.05,.947,'Would either scale work in the Navy videos?',20,ink,True)
    note(f,.05,.893,'Every curve starts at zero. Displayed changes are rounded and can have an unknown starting offset.',11,muted)
    data=load('cal-integrals')
    for n,(name,key,title) in enumerate([('GIMBAL','angle527','Gimbal'),
               ('GOFAST','angle527','Go Fast    /    faster observer model'),
               ('GOFAST','angle700','Go Fast    /    slower observer model')]):
        d=data[data['video']==name]
        a=d['frame']
        bottom=.65-.243*n
        ax=f.add_axes([.094,bottom,.84,.172])
        note(f,.096,bottom+.19,title,12,ink,True)
        ax.grid(axis='y',color=grid)
        ax.set(xlim=(1,1031),ylim=((-19,6) if not n else (-5,34)),ylabel='Change (ft)')
        ax.set_xticks([1,200,400,600,800,1000])
        ax.tick_params(axis='x',labelbottom=n==2)
        if not n: ax.axvspan(868,925,color='#e6f3fc')
        ok=d['refresh']==1
        ax.step(a[ok],d['clean_ft'][ok]-d['clean_ft'][0],color=ink,where='post',lw=1.4,label='Altitude digits')
        for val,col,style in [(g,blue,'-'),(.05,rust,'--')]:
            ax.plot(a,val*d[key],color=col,lw=2.2,ls=style,label=f'{val:.3f}° per WMV px')
            ax.text(1042,val*d[key][-1],f'{val*d[key][-1]:+.1f}',color=col,va='center',size=10,weight='bold')
        if n==2:ax.set_xlabel('Frame (first frame = 1)')
        if not n:ax.legend(ncol=3,loc='lower left',frameon=False,fontsize=10)
    note(f,.05,.045,'Shading marks frames 868–925 in Gimbal. These are trial observer heights. Neither scale fits all the digit changes.',10.5,muted)
    publish(f,'F18DTransfer')
    plt.close(f)

def evidence(s,imgs,g,h,p,control,table):
    f=plt.figure(figsize=(13,11),facecolor='white')
    note(f,.05,.96,'Reading the altitude display',20,ink,True)
    note(f,.05,.921,'Red channel. Shot C uses frames inside each step. “R” is the radar-height cue. A question mark flags a tentative reading.',11,muted)
    entries=[(k,i,n) for k in 'ABCDFG' for i,n in reads[k].items()]
    for j,(k,i,n) in enumerate(entries):
        x=.045+.184*(j%5);y=.827-.096*(j//5)
        ax,ay=shots[k][-2:]
        # Show mid-plateau digits to avoid blended refresh frames.
        original=i
        if k=="C" and i<169: i+=2
        frame(f,[x,y,.149,.060],imgs[i],ax,ax+123,ay-5,ay+35)
        txt=f'{k}   ·   {i}      {n:,}'+(' ?' if quality(k,original)=='uncertain' else '')
        note(f,x+.0745,y-.012,txt,10,ink,True,'center')
    note(f,.05,.392,'Two examples of the flashes',14,ink,True)
    note(f,.05,.357,'Watch the straight segment cross the curved outline, disappear and return. The background remains visible.',11,muted)
    for m,ns in enumerate([[82,86,90],[111,115,120]]):
        for j,i in enumerate(ns):
            x=.05+j*.307;y=.239-m*.137
            top=365 if m==0 else 420
            frame(f,[x,y,.285,.090],imgs[i],492,808,top,top+84)
            note(f,x+.1425,y-.015,('B' if m==0 else 'C')+f'    /    frame {i}',10,ink,True,'center')
    note(f,.05,.032,'Shot E omits the indicators. The bottom of the display is cut off in H. Neither enters the scale comparison.',10,muted)
    publish(f,'F18DReadings')
    plt.close(f)

def examples(series,samples):
    f=plt.figure(figsize=(12,9),facecolor='white')
    note(f,.049,.945,'Where the bar was measured',20,ink,True)
    note(f,.049,.899,'Cyan marks the fitted line between the arms. Yellow marks the circle center used for each shot.',11,muted)
    for j,(k,i,desc) in enumerate([('A',17,'circle position inferred'),('B',70,'right arm visible'),
        ('C',111,'both arms visible'),('D',185,'faint circle'),('F',275,'small gap'),('G',303,'small gap')]):
        y=.515-(j//3)*.377;x=.043+(j%3)*.312
        l,r,cx,cy,*_=shots[k]
        t=series[k]; q=i-l
        assert t['mask'][q]
        yi=int(cy)-54
        ax=frame(f,[x,y+.017,.29,.307],samples[i],cx-161,cx+161,yi,yi+269)
        m=t['m'][q]
        h=t['h'][q]
        slope=np.hypot(1,m)
        pt=cx-m*h/slope
        xs=np.array([pt-40,pt+40])
        ax.plot(xs,cy+h*slope+m*(xs-cx),c='#04e8ee',lw=1.5)
        ax.scatter(cx,cy,c='#ffd344',edgecolor='black',s=21,lw=.6)
        ax.annotate('',xy=(pt,cy+h/slope),xytext=(cx,cy),arrowprops=dict(arrowstyle='-',color='#ffd344',lw=1.1))
        note(f,x+.145,y-.010,f'{k}    /    frame {i}    /    {h:.1f} px',11,ink,True,'center')
        note(f,x+.145,y-.036,desc,10,muted,False,'center')
    note(f,.049,.044,'Source pixels before scaling. A is least reliable. Its circle is obscured and the position comes from the similar layout in B.',10.5,muted)
    publish(f,'F18DFrames')
    plt.close(f)

if __name__=='__main__':
    series,samples=extract()
    q=analysis(series)
    for func in (main,transfer,evidence):func(series,samples,*q)
    examples(series,samples)
