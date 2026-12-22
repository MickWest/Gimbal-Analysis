"""External check of vertical flight path symbology. Run from the project root."""
from pathlib import Path
import csv, hashlib
import cv2 as cv
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import cumulative_trapezoid
from bar_calibration import load,fit_error
from bar_consequences import near_effect,ocean

cv.setNumThreads(1)
O=Path('out')
O.mkdir(exist_ok=True)
SRC=Path('local/F18D.mp4')
FPS=25000/1001
WMV=168.  # outer ticks, center to center
# Inclusive frames, fixed VV center (A inferred, D faint), approximate tip span,
# first/last y at VV x and slope search seed, nominal Mach, altitude patch origin.
shots={
 'A': (1,51,633,231,263,374,351,.015,.66,817,603),
 'B': (52,108,637,230,264,412,408,-.065,.58,817,603),
 'C': (109,169,643,286.5,248,459,458,-.015,.78,786,641),
 'D': (170,206,689,295,260,336,355,.055,.68,860,658),
 'E': (207,274,None,None,None,None,None,None,None,0,0),
 'F': (275,294,649,286,248,301,299,.020,.69,795,639),
 'G': (295,316,644,284.5,247,298,301,.103,.82,785,639),
 'H': (317,350,645,305,266,312,312,-.245,None,800,677),
}
# Hand readings. Only endpoints are used for the noisy R shots. These are
# display values, not inferred heights. The final two C readings are tentative.
reads={
 'A':{1:3830,51:3940},'B':{52:4950,108:5240},
 'C':dict(zip(range(109,170,5),[20320,20350,20370,20400,20420,20440,
                               20470,20500,20520,20550,20570,20600,20620])),
 'D':{170:5310,206:5340},'E':{},
 'F':{275:16830,291:16840,294:16840},'G':{295:27170,300:27180,316:27180},'H':{}
}
def kind(k):
    return {'A':'R','B':'R','D':'R','E':'hidden','H':'cut off'}.get(k,'no R')
def quality(k,i):
    if i not in reads[k]: return ''
    if k=='C': return 'uncertain' if i>=164 else ('test' if i>=139 else 'train')
    return 'endpoint' if i in shots[k][:2] else 'switch'
def save(name,rows):
    with (O/('f18d-'+name+'.csv')).open('w') as h:
        w=csv.DictWriter(h,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:round(float(v),7) if isinstance(v,(float,np.floating)) and np.isfinite(v)
                          else ('' if isinstance(v,(float,np.floating)) else v) for k,v in row.items()})
def measure(src,k,i):
    l,r,x,y,span,first,last,m0,*_=shots[k]
    y0=np.interp(i,[l,r],[first,last])
    if k=='D': y0=np.interp(i,[170,181,191,206],[335,350,354,355])
    # Local contrast of long horizontal strokes. Only sample the two arms,
    # skipping their outer ticks and the central gap. Saturated areas contribute
    # little. Never use the digits, trial gain, or the other clips as predictors.
    u=src[185:515,425:870].astype('f')
    z=cv.GaussianBlur(u,(0,0),.9)-cv.GaussianBlur(u,(0,0),5)
    w=np.r_[np.arange(-111,-50,2),np.arange(51,112,2)].astype('f')
    mid=np.arange(-10,11)[:,None]+y0
    sl=np.arange(-7,8)[None,:]*.008+m0
    yy=(mid[...,None]+sl[...,None]*w-185).astype('f')
    xx=np.broadcast_to(w+(x-425),yy.shape)
    v=cv.remap(z,xx.reshape(-1,len(w)),yy.reshape(-1,len(w)),cv.INTER_LINEAR)
    v=np.clip(v,-3,35).reshape(*yy.shape)
    a,b=np.split(v,2,axis=-1)
    left,right=a.mean(-1),b.mean(-1)
    score=left+right
    # Single-arm fits can trade a change of intercept against a change in slope.
    # A weak preference for the shot's typical slope limits that degeneracy.
    reg=score-2.5*((sl-m0)/.056)**2
    j,q=np.unravel_index(reg.argmax(),reg.shape)
    dy=0.
    if 0<j<len(mid)-1:
        lo,hi,up=reg[j-1:j+2,q]
        if lo+up<2*hi: dy=.5*(lo-up)/(lo+up-2*hi)
    m=sl[0,q]
    h=(mid[j,0]+dy-y)/np.hypot(1,m)
    # Support across one long arm or both is required. Isolated bright
    # intersections with the large image circle should fail this test.
    support=(v[j,q].reshape(2,-1)>6).mean(1)
    good=bool(max(support)>=.48 and max(left[j,q],right[j,q])>=6 and 0<j<len(mid)-1)
    if k=="B": good=good and right[j,q]>=14  # omit partial flashes and the image circle
    return h,m,left[j,q],right[j,q],good

def integrate(q):return cumulative_trapezoid(q,dx=1/FPS,initial=0.)
def calc(gap,vel,gain): return integrate(vel*np.sin(np.deg2rad(gap*gain)))
def fit(s,ids,steady=False):
    # Free altitude origin, one scalar. Constant-speed, no-wind scenario.
    t=s['t'][ids]
    y=s['alt'][ids]
    if steady:
        rate,orig=np.polyfit(t,y,1)
        return rate,orig+rate*s['t']
    def model(g):return calc(s['norm'],s['v'],g)
    def residual(g):
        z=model(g)[ids]
        return np.dot(z-z.mean(),y-z)/np.ptp(z)
    g=brentq(residual,.001,.2)
    return g,model(g)+(y-model(g)[ids]).mean()

def extract():
    assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='bd8328651ad89c516c6934bdfcf860cec403b0f1de8385f25dcdfb779b34c325'
    v=cv.VideoCapture(str(SRC))
    assert abs(v.get(cv.CAP_PROP_FPS)-FPS)<.001
    series={};samples={}
    for k,(l,r,x,y,span,_,_,_,mach,ax,ay) in shots.items():
        a=np.arange(l,r+1)
        alt=np.array([reads[k].get(i,np.nan) for i in a])
        raw=[]
        for i in a:
            ok,frame=v.read()
            assert ok and frame.shape==(720,1280,3)
            if i in reads[k] or i in [17,70,82,86,90,115,120,185,303] or (k=="C" and i-2 in reads[k]):
                samples[i]=frame
            raw.append(measure(frame[...,2],k,i) if x else [np.nan]*4+[False])
        h,m,ls,rs,good=np.array(raw).T
        mask=good.astype(bool)
        if x:
            assert sum(mask)>1,k
            gap=np.interp(a,a[mask],h[mask])
            norm=WMV*gap/span
            print(k,'pass',mask.sum(),'of',len(a),'first and last',a[mask][[0,-1]],
                  'gap',np.round([gap.min(),gap.mean(),gap.max()],2),'mean normalized',round(norm.mean(),3),
                  'slope',round(np.median(m[mask]),3))
        else:gap=norm=h
        # Mach times an ISA sound speed proxy, using displayed altitude for
        # unmarked shots. R heights are just low-altitude temperature scenarios.
        tas=mach*np.sqrt(1.4*287.05*(288.15-.0065*np.nanmean(alt)*.3048))/.3048 if mach else np.nan
        series[k]=dict(a=a,alt=alt,t=(a-l)/FPS,h=h,m=m,ls=ls,rs=rs,mask=mask,
                       gap=gap,norm=norm,v=tas)
    assert not v.read()[0]
    v.release()
    return series,samples
def analysis(s):
    c=s['C']
    train=np.arange(0,30,5)
    test=np.arange(30,51,5)
    clear=np.r_[train,test]
    g,h=fit(c,clear)
    train_g,p=fit(c,train)
    rate,control=fit(c,train,True)
    def rmse(a): return np.sqrt(np.mean(a*a))
    print('C train',train_g,'test errors',rmse((p-c['alt'])[test]),rmse((control-c['alt'])[test]),'constant',rate)
    print('C fit',g,'including tentative end',fit(c,np.arange(0,61,5))[0], 'full trial height',h[-1]-h[0])
    print('C rate',fit(c,clear,True)[0],'angle',g*c['norm'].mean(),'velocity +/-10%',*[np.rad2deg(np.arcsin(125/(c['v']*k)))/c['norm'].mean() for k in [1.1,.9]])
    rows=[];tot=[]
    for k,d in s.items():
        a,t,h0,alt,vel=[d[q] for q in ['a','t','norm','alt','v']]
        avg=np.mean(h0)
        first,last=alt[0],alt[-1]
        if k=='C':
            last=alt[50];end=50
        else:end=len(a)-1
        def inv(v):return brentq(lambda k:calc(h0,vel,k)[end]-v,0,.25)
        def amplitude(z):return calc(h0,vel,z)
        lo=hi=endpoint=np.nan
        if np.isfinite(vel):
            endpoint=inv(last-first)
            lo=inv(max(0,last-first-10));hi=inv(last-first+10)
        linear,trial=amplitude(g),amplitude(.05)
        measured=d['mask']
        seen=h0[measured]
        tot.append(dict(shot=k,first=a[0],last=a[-1],altitude_type=kind(k),bar_fits=measured.sum(),
                vv_x=shots[k][2],vv_y=shots[k][3],span_px=shots[k][4],mach_proxy=shots[k][8],
                speed_fps=vel,mean_gap_px=np.mean(d['gap']),mean_wmv_px=avg,
                min_seen_wmv_px=min(seen,default=np.nan),max_seen_wmv_px=max(seen,default=np.nan),
                compare_through=a[end],elapsed_s=t[end],from_ft=first,to_ft=last,change_ft=last-first,
                required_gain=endpoint,rounding_low=lo,rounding_high=hi,
                trial_050_ft=trial[end],trial_C_ft=linear[end]))
        for j,i in enumerate(a):
            ok=measured[j]
            rows.append(dict(shot=k,frame=i,time_s=(i-1)/FPS,local_s=t[j],read_ft=alt[j],reading=quality(k,i),
                        left_score=d['ls'][j],right_score=d['rs'][j],accepted=int(ok),
                        slope=d['m'][j] if ok else '',measured_down_px=d['h'][j] if ok else '',
                        down_with_fill_px=d['gap'][j],wmv_blue_px=-h0[j],
                        signed_climb_px_s=integrate(h0)[j],trial_050_ft=trial[j],trial_C_ft=linear[j],
                        c_early_prediction_ft=p[j] if k=='C' else '',c_constant_ft=control[j] if k=='C' else ''))
    save('frames',rows);save('shots',tot)
    return g,h,p,control,tot

def effects(g):
    from bar_consequences import project
    import straight as st,three_fit as m,json
    src=load('cal-integrals')
    gf=load('cal-gofast')
    links=st.Links(group=False)
    models=json.loads(Path('data/straight-fit.json').read_text())['models']
    base=m.M.camera.copy()
    out=[];fits=[];full=[];water=[]
    try:
        for gain in [0.,.05,g]:
            for name,key in [('GIMBAL','angle527'),('GOFAST','angle527'),('GOFAST','angle700')]:
                d=src[src['video']==name]
                valid=d['refresh']==1
                z=d[key]*gain
                out.append(dict(video=name,branch=key,gain=gain,end_ft=z[-1],low_ft=min(z),high_ft=max(z),
                    extra_ft=fit_error(z[valid],d['clean_ft'][valid],1.),
                    span531_ft=np.ptp(z[530:]),during_ft=z[924]-z[867]))
                if name=='GOFAST':
                    water.append(dict(model=key,gain=gain,**ocean(gf,key[-3:],z)))
                    continue
                for mode in ['nominal','smooth']:
                    xy=project(links,models[mode],z)
                    rms=st.rms(xy-links.all)
                    if not gain:np.testing.assert_allclose(rms,models[mode]['rms'],atol=.001,rtol=0)
                    full.append(dict(gain=gain,track=mode,rms_left=rms[0],rms_up=rms[1]))
                delta=near_effect(z)
                try:
                    m.M.camera=base+m.M.up*((z[m.F-1]-z[m.ANCH-1])*m.FT)[:,None]
                    sample=m.Sample()
                    for kind in ['level','arch','jerk']:
                        near=kind=='jerk'
                        params=m.minimax(sample,kind,near)
                        pred=sample.predict((m.near_local if near else m.jet_axes)(params,kind))
                        fits.append(dict(gain=gain,kind=kind,
                            fixed_far_extra_up_px=delta[0,1],fixed_near_extra_up_px=delta[1,1],
                            fixed_rays_extra_up_px=delta[2,1],max_xy_miss_px=max(m.norm(pred-sample.obs)),
                            nm_868=params[0] if not near else '',peak_ft=params[3] if kind=='arch' else '',
                            **{'p'+str(n+1):v for n,v in enumerate([*params]+['']*(4-len(params)))}))
                finally:m.M.camera=base
    finally:m.M.camera=base
    for key,arr in [('transfer',out),('three',fits),('full',full),('water',water)]:save(key,arr)

def pairs(g):
    # Keep the original replay code and archived results unchanged. Substitute
    # this study's trial table and output name for the duration of the replay.
    import bar_ocean as bo
    from unittest.mock import patch
    rows=np.array([(model,tag,gain) for model in ('angle527','angle700')
            for tag,gain in [('flat',0.),('trial_050',.05),('trial_C',g)]],
            dtype=[('model','U8'),('scale','U10'),('gain',float)])
    def get(name):return rows if name=='cal-ocean' else load(name)
    with patch.object(bo,'load',get),patch.object(bo,'save',save):bo.run()

def checks(s,g):
    # A second locator uses only the observed flash cadence and approximate
    # tilt. No fitted gap, acceptance mask, altitude or local y search window.
    cap=cv.VideoCapture(str(SRC))
    rows=[]
    for k in 'ABC':
        l,r,x,y,span,_,_,m,*_=shots[k]
        stack=[]
        for i in range(l,r+1):
            ok,frame=cap.read()
            assert ok
            if k=='A':continue
            xx=x+np.r_[-113:-52,53:114]
            yy=y+np.arange(10,238)[:,None]+(xx-x)*m
            a=frame[np.rint(yy).astype(int),xx,2].astype(float)
            stack.append(np.clip(a[6:-6]-.5*(a[:-12]+a[12:]),-40,65))
        if not stack:continue
        on=((np.arange(l,r+1)-9)%10)<5
        signal=np.mean(stack,axis=2)
        z=signal[on].mean(0)-signal[~on].mean(0)
        for i,v in enumerate(z):
            rows.append(dict(shot=k,vertical_px=i+16,normal_px=(i+16)/np.hypot(1,m),contrast=v))
        peak=(z.argmax()+16)/np.hypot(1,m)
        print(k,'timed contrast peak (normal px)',peak)
        assert abs(peak-s[k]['gap'].mean())<2
    cap.release()
    save('contrast',rows)
    for k in 'FG':
        d=s[k]
        y=np.where(d['a']>=list(reads[k])[1],10.,0.)
        for scale in [.05,g]:
            e=y-calc(d['norm'],d['v'],scale)
            assert e.max()-5<e.min()+5
            print(k,scale,'feasible initial height above first digit',e.max()-5,e.min()+5)
    assert sum(len(d['a']) for d in s.values())==350
    for case in ['A','D']:
        d=s[case]
        gain=brentq(lambda q:calc(d['norm'],d['v'],q)[-1]-(d['alt'][-1]-d['alt'][0]),0,.2)
        other=s['D' if case=='A' else 'A']
        print('from',case,'prediction in other R shot',calc(other['norm'],other['v'],gain)[-1])

def ticks():
    from arms import decode,names
    table=load('arms-video')
    for name,ref in zip(names,load('arms-summary')):
        assert ref['video']==name
        y,x=np.mgrid[2.5:10.:.25,-100.:100.1:.25]
        block=[]
        for row,im in zip(table[table['video']==name],decode(name)):
            if not row['accepted']:continue
            a=-np.deg2rad(row['bank_deg'])
            u=ref['circle_x']+x*np.cos(a)-(y-row['raw_offset'])*np.sin(a)
            v=ref['circle_y']+x*np.sin(a)+(y-row['raw_offset'])*np.cos(a)
            block.append(cv.remap(im,u.astype('f'),v.astype('f'),cv.INTER_LINEAR))
            if len(block)==180:break
        p=np.median(block,axis=0).mean(0)
        span=(len(p)-125+np.argmax(p[-125:])-np.argmax(p[:125]))*.25
        print(name,'tick span px',span)
        assert abs(span-WMV)<=2

if __name__=='__main__':
    import sys
    s,photos=extract()
    summary=analysis(s)
    checks(s,summary[0])
    effects(summary[0])
    if '--wmv' in sys.argv:ticks()
    if '--pairs' in sys.argv:pairs(summary[0])
