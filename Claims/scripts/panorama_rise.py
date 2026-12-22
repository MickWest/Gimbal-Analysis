"""S09. Follow the moving tile and check the apparent rise against the original clouds."""
import numpy as np
import cv2 as cv
from scipy.ndimage import median_filter
from redline import clip, decode, poses, center, centroid, save

# Hand-read moving frame numbers. The edit occasionally skips or repeats a picture.
marks = {65:771,80:786,101:807,113:819,122:828,125:831,135:841,
         143:848,150:856,162:868,164:870,170:876,175:881,180:886,185:891,
         189:895,193:899,194:900,195:901,199:904,205:911,210:915,217:922,220:925,
         237:941,249:954,265:970,271:975,280:985,292:996,300:1005,312:1017}
start,end=868,925
def load(name):
    return np.genfromtxt("data/"+name+".csv",names=True,delimiter=",",dtype=None,encoding="utf8")

def sub(l,c,h):
    return .5*(l-h)/(l-2*c+h)

def symbol(gray,px,radius=4):
    # Zero-mean normalized correlation with a circular ridge and three short spokes.
    # The search uses only x from the black shape. All symbol y values are measured.
    a=gray[294:340,px-42:px+1].astype(np.float32)
    a-=np.median(a,axis=1,keepdims=True)
    yy,xx=np.mgrid[-7:8,-7:8]
    t=np.exp(-.5*((np.hypot(xx,yy)-radius)/1.1)**2)
    for k in [-38,-128,142]:
        x0,y0=np.cos(np.deg2rad(k)),np.sin(np.deg2rad(k))
        t+=.86*np.exp(-.5*((xx*y0-yy*x0)/1.3)**2)*(xx*x0+yy*y0>4)
    score=cv.matchTemplate(a,t.astype(np.float32),cv.TM_CCOEFF_NORMED)
    v,u=np.unravel_index(score[10:24,6:23].argmax(),(14,17))
    v,u=v+10,u+6
    assert 10<v<23 and 6<u<22,(v,u,px)
    return (px-35+u+sub(*score[v,u-1:u+2]),301+v+sub(*score[v-1:v+2,u]),score[v,u])

def montage():
    v=cv.VideoCapture(clip)
    rows=[]
    pictures={}
    for i in range(316):
        ok,f=v.read()
        assert ok
        if i<60: continue
        y,x=np.where(f[130:240,:,1]>72)
        apex=round(np.median(x[y<y.min()+3]))
        g=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
        roi=g[330:370,apex-55:apex+20]
        (px,py),axis,area=centroid(roi,38)
        assert 30<area<200 and 3<px<72
        px,py=px+apex-55,py+330
        red=(f[310:330,216:365,2].astype(float)-f[310:330,216:365,1]).mean(1)
        stripe=np.mean(np.flatnonzero(red>.8*red.max()))+310
        sx,sy,corr=symbol(g,round(px))
        sy2=symbol(g,round(px),4.5)[1]
        rows.append(dict(edit_zero=i,read_frame=marks.get(i,""),
            approx_frame=np.interp(i,list(marks),list(marks.values())),red_y=stripe,
            ring_x=sx,ring_y=sy,ring_corr=float(corr),ring_y_alt=sy2,
            patch_x=px,patch_y=py,patch_y_alt=centroid(roi,26)[0][1]+330))
        if i in marks:
            pictures[marks[i]]=f[:,:,::-1].copy()
    v.release()
    old=load("red-edit")
    def col(k):return np.array([r[k] for r in rows])
    np.testing.assert_allclose(col("patch_y")[:len(old)],old["patch_y"],atol=1e-5)
    assert np.all(col("red_y")==320.5)
    # A *horizontal* extension of the earlier row. No slope, shift or camera model fitted.
    pre=(col("edit_zero")>=65)&(col("edit_zero")<=101)
    # In the edit the front tile is 831. Measure the fixed earlier
    # copies to its right and the later pair to its left directly from that picture.
    gray=cv.cvtColor(pictures[831],cv.COLOR_RGB2GRAY)
    array=[]
    for cut in (38,26):
        n,_,stats,xy=cv.connectedComponentsWithStats((gray[330:370,325:760]<=cut).astype(np.uint8))
        points=sorted([tuple(xy[k]+[325,330]) for k in range(1,n) if stats[k,4]>30])
        assert len(points)==6
        for (x,y),f in zip(points,[1017,996,831,807,786,765]):
            array.append(dict(cutoff=cut,approx_frame=f,x=x,y=y,above_right_row=np.median([z for _,z in points[3:]])-y))
    save("panorama-copies",array)
    for suffix in ("","_alt"):
        patch=col("patch_y"+suffix)
        baseline=float(np.median([r["y"] for r in array if r["cutoff"]==(26 if suffix else 38)
                                  and r["approx_frame"]<=807]))
        for row,dy in zip(rows,np.median(patch[pre])-patch):
            row["patch_above_moving"+suffix]=dy
        for k,ys in [("ring_above_red",col("red_y")-col("ring_y"+suffix)),
                     ("patch_above_row",baseline-patch)]:
            for row,dy,s in zip(rows,ys,median_filter(ys,7,mode="nearest")):
                row[k+suffix]=dy
                row[k+suffix+"_med7"]=s
    rows=rows[5:-3]
    thresholds=[]
    for key in ("ring_above_red","patch_above_row"):
        for suffix in ("","_alt"):
            v=col(key+suffix+"_med7")
            for level in ([0,1,2,3,4,5] if key=="ring_above_red" else [1,2,3,4,5]):
                idx=next(i for i in range(len(rows)-6) if min(v[i:i+7])>=level)
                thresholds.append(dict(feature=key+suffix,threshold_px=level,edit_zero=rows[idx]["edit_zero"],
                                       approx_frame=rows[idx]["approx_frame"]))
    save("panorama-thresholds",thresholds)
    save("panorama-edit",rows)
    return rows,pictures

def native():
    tab=load("red-native")
    axis=load("threeway")
    pc=load("straight-centroids")
    outrows=[]
    trends=[]
    for law in ("projected","additive"):
        pose=poses(law)
        rows=tab[tab['method']==law]
        first=rows[rows["label"]==start][0]
        x0,y0=np.array([first["patch_native_x"],first["patch_native_y"]])-center
        for f in range(771,1018):
            i=f-1
            x,y,theta=pose[i]
            c,s=np.cos(np.deg2rad(theta)),np.sin(np.deg2rad(theta))
            # Native y increases downwards. Following stabilization, report up as positive.
            dx,dy=np.array([pc["x"][i],pc["y"][i]])-center
            common=-y-first["center_up"]
            frozen=-s*x0-c*y0-(first["patch_up"]-first["center_up"])
            r=dict(method=law,frame=f,roll_correction_deg=-theta,
                   angle_ccw=axis["screen_ccw_deg"][i],center_up=common,
                   ring_up=-y+59*c-first["ring_up"],ring_rotation_only=59*c-(first["ring_up"]-first["center_up"]),
                   patch_left=first["patch_x"]-(x+c*dx-s*dy),patch_up=-y-s*dx-c*dy-first["patch_up"],
                   patch_rotation_only=frozen,patch_internal=-s*(dx-x0)-c*(dy-y0))
            if f<=1016:
                row=rows[f-706]
                assert int(row['label'])==f
                for k in ['ring_up','patch_up','center_up']:
                    # The earlier, smaller crop clips the moving patch at the very end.
                    if k=="patch_up" and 995<=f<=1001: continue
                    assert abs(r[k]-(row[k]-first[k]))<.00005,(k,f)
            assert abs(r["patch_up"]-common-frozen-r["patch_internal"])<.00005
            outrows.append(r)
        block=outrows[-247:]
        for a in [771,807,811,831]:
            prior=[r for r in block if a<=r["frame"]<=start]
            slope=np.polyfit([r["patch_left"] for r in prior],[r["patch_up"] for r in prior],1)[0]
            for b in [925,996,1017]:
                row=block[b-771]
                trends.append(dict(method=law,fit_first=a,fit_last=start,frame=b,
                   slope_deg=np.rad2deg(np.arctan(slope)),measured=row["patch_up"],
                   continued_from_868=slope*row["patch_left"],excess=row["patch_up"]-slope*row["patch_left"]))
    save("panorama-native",outrows)
    save("panorama-trends",trends)
    return outrows

def cloud_profiles():
    # One-step endpoint comparison. Each view pivots at its own measured dark centroid.
    # Thus a purely sideways cloud match corresponds to zero dark-centroid rise.
    raw=decode()
    pc=load("straight-centroids")
    i,j=start-1,end-1
    pose=poses("projected")
    first=-pose[i,2]
    def xy(k): return np.array([pc["x"][k],pc["y"][k]])
    origin=np.array([260.,190.])
    def view(k,angle):
        m=cv.getRotationMatrix2D(tuple(xy(k)),angle,1)
        m[:,2]+=origin-xy(k)
        return cv.warpAffine(raw[k],m,(520,400)).astype(np.float32)
    a=view(i,first)
    crops=[(-105,57,150,75),(-105,57,150,43),(-105,100,150,32),(-105,55,72,60),
           (-30,55,72,60),(-130,95,145,51)]
    rows=[]
    for roll in [*np.arange(-12,12.01,.1),pose[j,2]-pose[i,2]]:
        b=view(j,first-roll)
        for n,(x,y,w,h) in enumerate(crops):
            x+=260
            y+=190
            template=a[y:y+h,x:x+w]
            search=b[y-20:y+h+20,x+75:x+w+125]
            s=cv.matchTemplate(search,template,cv.TM_CCOEFF_NORMED)
            # Same integer grid and same freedom in x for both fits.
            _,peak,_,(p,q)=cv.minMaxLoc(s)
            inside=(0<p<50 and 0<q<40)
            dy=q-20+(sub(*s[q-1:q+2,p]) if inside else 0)
            rows.append(dict(crop=n+1,x=x-260,y=y-190,width=w,height=h,roll_change=roll,
                right=p+75,patch_up=dy,correlation=peak,at_boundary=int(not inside),
                level_right=75+s[20].argmax(),level_correlation=float(s[20].max())))
    save("panorama-clouds",rows)
    for n in range(len(crops)):
        subrows=rows[n::len(crops)]
        free=max(subrows,key=lambda r:r["correlation"])
        flat=max(subrows,key=lambda r:r["level_correlation"])
        print("Crop",n+1,"fixed",round(subrows[-1]["patch_up"],2),"free",np.round([free["roll_change"],
              free["patch_up"],free["correlation"]],3),"flat",np.round([flat["roll_change"],flat["level_correlation"]],3))
    # Score each solution in a disjoint region, with no change to either shift or roll.
    hold=[]
    for train,test in [(2,3),(3,2),(4,5),(5,4)]:
        train_rows=rows[train-1::len(crops)]
        for key in ("correlation","level_correlation"):
            r=max(train_rows,key=lambda row:row[key])
            x,y,w,h=crops[test-1]
            x+=260
            y+=190
            dx=r["right"] if key=="correlation" else r["level_right"]
            dy=round(r["patch_up"]) if key=="correlation" else 0
            b=view(j,first-r["roll_change"])
            u=a[y:y+h,x:x+w]
            v=b[y+dy:y+dy+h,x+dx:x+dx+w]
            score=float(cv.matchTemplate(v,u,cv.TM_CCOEFF_NORMED)[0,0])
            hold.append(dict(train=train,test=test,motion="free" if key=="correlation" else "level",
                roll_change=r["roll_change"],right=dx,down=dy,train_corr=r[key],test_corr=score))
    save("panorama-holdout",hold)
    return rows

if __name__=="__main__":
    montage()
    native()
    cloud_profiles()
