"""S14. Recover the relative position of the two display symbols directly from each WMV."""
from pathlib import Path
import subprocess as sp
import numpy as np
import cv2 as cv
from scipy.optimize import least_squares
from scipy.ndimage import uniform_filter1d

cv.setNumThreads(1)
O=Path("out")
O.mkdir(exist_ok=True)
names=['GIMBAL','GOFAST']
def decode(name):
    raw=sp.check_output(['ffmpeg','-cpuflags','0','-v','error','-i','local/'+name+'.wmv','-map','0:v:0',
                      '-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
    return np.frombuffer(raw,np.uint8).reshape(1031,480,640)
def circle(img):
    # Fit the crest of the median bright ring. Mask its three stalk junctions.
    y,x=np.mgrid[172:193,307:329]
    z=img[172:193,307:329]
    rad=np.hypot(x-317.5,y-182.3)
    keep=(rad>3.3)&(rad<9.6)&(abs(y-182.3)>1.7)&~((abs(x-317.5)<2.6)&(y<182))
    def residual(q):
        a,b,r,s,sigma,bg,amp=q
        d=np.hypot((x-a)/r,(y-b)/s)-1
        return (bg+amp*np.exp(-.5*(d/sigma)**2)-z)[keep]
    return least_squares(residual,[317.5,182.3,6.6,6.4,.16,50,100],loss='soft_l1',f_scale=15).x
Y,X=np.mgrid[105:261,223:413]
def prep(frame):
    src=frame[105:261,223:413].astype(np.float32)
    return src-cv.GaussianBlur(src,(0,0),2.)
def fitline(im,center,lo=31,hi=74,threshold=20.,power=1.5):
    x,y=X-center[0],Y-center[1]
    ok=(x*x+y*y>lo**2)&(x*x+y*y<hi**2)&(im>threshold)
    x,y,v=x[ok],y[ok],im[ok].astype(float)-threshold
    # Coarse angle from the two bright opposing arms, no prior bank samples.
    a=np.arctan2(2*np.sum(v*v*x*y),np.sum(v*v*(x*x-y*y)))/2
    h=0.
    for width in [9.,4.,3.,3.]:
        c,s=np.cos(a),np.sin(a)
        t=x*c+y*s
        d=x*s-y*c
        w=(v**power)*(abs(d-h)<width)
        if w.sum()==0:return [np.nan]*5
        u,b=np.average([x,y],axis=1,weights=w)
        xx=x-u
        yy=y-b
        a=np.arctan2(2*np.sum(w*xx*yy),np.sum(w*(xx*xx-yy*yy)))/2
        h=u*np.sin(a)-b*np.cos(a)
    res=x*np.sin(a)-y*np.cos(a)-h
    rms=np.sqrt(np.average(res**2,weights=w))
    l,r=[np.sum((w>0)&(sign*t>0)) for sign in (-1,1)]
    return [-np.rad2deg(a),h,rms,l,r]
def mean(x,good=None,n=31):
    if good is None:good=np.isfinite(x)
    def run(a):return uniform_filter1d(a.astype(float),n,mode='constant')
    return run(np.where(good,x,0))/run(good)
def digitize(index):
    # Independently read Zaine’s graph. Grid and tick locations are in
    # screenshot pixels. Do not use the graphic for the video measurements.
    from figure_samples import tracks
    f=np.arange(1031)
    xp=np.polyval(np.polyfit([0,200,400,600,800,1000],[200,478,757,1035,1314,1593],1),f)
    out=[]
    for color in [0,2]:
        ygrid,labels=[
            [([141,207,273,339,405,471,537],[2,1.5,1,.5,0,-.5,-1]),
             ([120,182,245,308,371,434,497,559],np.arange(-22.5,-40.1,-2.5))],
            [([657,709,762,814,866,919,971,1024,1076],np.arange(.5,-3.6,-.5)),
             ([692,778,865,951,1037],np.arange(0,-21,-5))]][index][int(color==2)]
        coeff=np.polyfit(ygrid,labels,1)
        xx,yy=zip(*tracks(index,"blue" if color==0 else "red"))
        assert np.diff(xx).max()<10
        out.append(np.polyval(coeff,np.interp(xp,xx,yy)))
    return out

def locate(frames,name):
    med=np.zeros((480,640))
    area=frames[:,166:200,295:341]
    med[166:200,295:341]=np.median(area,axis=0)
    ref=circle(med)[:2]
    # Independent estimate of any translation of the central symbol.
    tpl=med[170:194,305:331].astype('float32')
    shifts=[]
    for a in area:
        m=cv.matchTemplate(a[2:30,8:38].astype('float32'),tpl,cv.TM_CCOEFF_NORMED)
        def peak(v):return .5*(v[1]-v[3])/(v[1]-2*v[2]+v[3])
        assert m.argmax()==12
        shifts.append([peak(m[2,:]),peak(m[:,2])])
    # The change in the tens digit separates displayed 25,000 and 25,010.
    # Classify only if it looks nearer to one of two visually read examples.
    glyph=frames[:,420:435,454:465].astype(float)
    glyph-=glyph.mean(axis=(1,2),keepdims=True)
    glyph/=np.linalg.norm(glyph,axis=(1,2),keepdims=True)
    t1,t0=(60,420) if name=='GIMBAL' else (860,40)
    one,zero=[np.median(glyph[t-4:t+5],axis=0) for t in (t1,t0)]
    score=np.sum((glyph-(one+zero)*.5)*(one-zero),axis=(1,2))/np.sum((one-zero)**2)
    return ref,np.array(shifts),score

def save(file,rows):
    import csv
    with (O/('arms-'+file+'.csv')).open('w') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:(round(float(v),6) if np.isfinite(v) else '') if
                   isinstance(v,(float,np.floating)) else v for k,v in row.items()})

def rmse(a):return np.sqrt(np.nanmean(a*a))

def compare():
    rows=[]
    scores=[]
    for ix,name in enumerate(names):
        frames=decode(name)
        center,shift,glyph=locate(frames,name)
        offsets=[]
        for frame in frames:
            im=prep(frame)
            offsets.append([fitline(im,center),fitline(im,center,36,68,10.,2.)])
        a,alt=np.array(offsets).transpose(1,0,2)
        bank,raw,width,nl,nr=a.T
        ok=(width<.60)&(nl>=35)&(nr>=35)&np.isfinite(raw)
        d=mean(raw,ok)
        b=mean(bank,ok)
        blue,red=digitize(ix)
        # Use only the recorded frames with measurements for the bank comparison.
        good=ok&np.isfinite(alt[:,1])&(alt[:,2]<.6)
        t=np.deg2rad(-bank)
        motion=shift[:,0]*np.sin(t)-shift[:,1]*np.cos(t)
        h=raw+motion
        delta=(317.5-center[0])*np.sin(t)-(182.5-center[1])*np.cos(t)
        # Largest reversed offset at nearly equal centered bank, descriptive.
        i,j=np.where(abs(b[:,None]-b[None,:])<.02)
        k=np.argmax(d[i]-d[j])
        u,v=i[k],j[k]
        stats=dict(video=name,accepted=int(ok.sum()),circle_x=center[0],circle_y=center[1],
            min_px=d.min(),min_frame=d.argmin()+1,max_px=d.max(),max_frame=d.argmax()+1,
            chart_r=np.corrcoef(blue,d)[0,1],chart_bias=np.mean(d-blue),
            chart_rmse=rmse(d-blue),chart_bank_rmse=rmse((bank-red)[ok]),
            correlation_with_bank=np.corrcoef(d,b)[0,1],
            arm_check_rms=rmse((alt[:,1]-raw)[good]),shift_rms=rmse(motion[ok]),
            shift_95=np.percentile(abs(motion[ok]),95),
            same_bank_a=u+1,bank_a=b[u],offset_a=d[u],
            same_bank_b=v+1,bank_b=b[v],offset_b=d[v],
            count_25000=int(sum(glyph<-.20)),count_25010=int(sum(glyph>.20)),
            uncertain=int(sum(abs(glyph)<=.20)))
        scores.append(stats)
        print(name,stats)
        for i in range(len(a)):
            rows.append(dict(video=name,frame=i+1,wmv_zero=i,seconds=i*1001/30000,
                accepted=int(ok[i]),bank_deg=bank[i],raw_offset=raw[i],width=width[i],n_left=nl[i],n_right=nr[i],
                centered_offset=d[i],centered_bank=b[i],other_fit=alt[i,1],moving_center=h[i],
                nominal_center=raw[i]+delta[i],ring_dx=shift[i,0],ring_dy=shift[i,1],
                chart_offset=blue[i],chart_bank=red[i],altitude_ft=(25010 if glyph[i]>0 else 25000)
                if abs(glyph[i])>.20 else '',digit_score=glyph[i]))
        del frames
    save('video',rows)
    save('summary',scores)
    return rows

def rise(rows):
    d=np.genfromtxt('data/red-native.csv',names=True,delimiter=',',dtype=None,encoding='utf-8')
    d=d[d['method']=='projected']
    a=d[d['label']==868][0]
    series=[]
    for r in d[(d['label']>=811)&(d['label']<=982)]:
        f=r['label']
        row=rows[f-1]
        assert row['video']=='GIMBAL' and row['accepted'] and row['frame']==f
        series.append(dict(frame=f,wmv_zero=f-1,offset=row['raw_offset'],smooth=row['centered_offset'],
            offset_change=row['raw_offset']-rows[867]['raw_offset'],bank=row['bank_deg'],
            pivot=r['center_up']-a['center_up'],circle=r['ring_up']-a['ring_up'],
            arms=r['arms_up']-a['arms_up'],object=r['patch_up']-a['patch_up'],
            alt=row['altitude_ft'],arm_vs_circle=r['arms_up']-a['arms_up']-r['ring_up']+a['ring_up']))
    save('turn',series)
    print('Turn',series[114])
    print('Raw, centered, alternative, moving and nominal-center zero crossings as frame pairs')
    for k in ['raw_offset','centered_offset','other_fit','moving_center','nominal_center']:
        y=np.array([r[k] for r in rows[:1031]])
        cross=np.flatnonzero(np.diff(np.sign(y[867:981])))+868
        print(k, y[924]-y[867],cross)
if __name__=='__main__':
    rise(compare())
