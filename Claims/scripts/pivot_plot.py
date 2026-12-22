"""Make four cloud mosaics and overlay cutouts at their authentic locations."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from redline import cv,center,decode,out
from pivot import K,LO,HI,MODES,compute
from functools import lru_cache
import warnings

Z=5
W,H=680,228
X,Y=254,86
bg='#091725'
ink='#f2f7ff'
muted='#a9c0d1'
cyan='#4af4e3'
gold='#ffcd72'
red='#ff6475'
grid='#264051'
tints=['#ffcc79','#58e1da','#c4acff','#8cc8ff']
@lru_cache(None)
def face(n,b):
    p=Path('/System/Library/Fonts/Supplemental')/('Arial Bold.ttf' if b else 'Arial.ttf')
    return ImageFont.truetype(str(p) if p.exists() else 'DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(d,x,y,s,n,c=ink,b=False,an='lm',shade=0):
    d.text((round(x),round(y)),s,fill=c,font=face(n,b),anchor=an,stroke_width=shade,stroke_fill=bg)

def transform(r):
    m=cv.getRotationMatrix2D(tuple(center),r['level_ccw_deg'],1.)
    m[:,2]+=np.array([X+r['pivot_x'],Y-r['pivot_up']])-center
    return m

def sky(frames,rows):
    # Temporal median of nearby source samples. Reject the center region,
    # aircraft markings, edges and labels before stacking.
    mask=np.zeros((480,640),np.uint8)
    mask[64:381,164:475]=1
    mask[121:246,230:402]=0
    mask[204:278,271:370]=0
    layers=[]
    for r in rows[::3]:
        m=transform(r)
        raw=frames[r['wmv_zero']]
        w=cv.warpAffine(raw,m,(W,H)).astype('f')
        good=cv.warpAffine(mask,m,(W,H),flags=cv.INTER_NEAREST)
        w[good==0]=np.nan
        layers.append(w)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',category=RuntimeWarning)
        sky=np.nanmedian(np.stack(layers),axis=0)
    assert np.isfinite(sky[Y-16:Y+20,32:644]).all()
    sky=np.nan_to_num(sky).astype('uint8')
    return Image.fromarray(cv.resize(sky,(Z*W,Z*H),interpolation=cv.INTER_CUBIC)).convert('RGB')

def patch(f,r):
    # Retain original grayscale intensities in the largest dark component and
    # its anti-aliased rim. Composite overlapping copies with the darker value.
    roi=f[202:278,272:368]
    _,labels,stats,means=cv.connectedComponentsWithStats((roi<=20).astype('uint8'))
    j=1+stats[1:,4].argmax()
    m=transform(r)
    p=m@np.r_[means[j]+[272,202],1]
    np.testing.assert_allclose(p,[X+r['object_x'],Y-r['object_up']],atol=.0001)
    mask=(labels==j).astype('uint8')
    rim=cv.dilate(mask,np.ones((3,3),np.uint8))
    # Warp the cutout around its actual center. No rotation or scaling beyond leveling and uniform zoom.
    x,y=np.round(p*Z).astype(int)-22*Z
    m[:,2]+=m[:,:2]@[272,202]
    m*=Z
    m[:,2]-=[x,y]
    stamp=cv.warpAffine(roi,m,(44*Z,44*Z))
    alpha=cv.warpAffine(rim*255,m,(44*Z,44*Z))/255
    src=np.round(255*(1-alpha)+stamp*alpha).astype('uint8')
    return x,y,src

def cutouts(frames,rows):
    stamps=np.full((Z*H,Z*W),255,np.uint8)
    for r in rows:
        if not r['cutout']:continue
        x,y,src=patch(frames[r['wmv_zero']],r)
        part=stamps[y:y+44*Z,x:x+44*Z]
        np.minimum(part,src,out=part)
    return stamps

def dot(d,p,r,c,border=0):
    x,y=p
    d.ellipse((x-r,y-r,x+r,y+r),c,outline=bg if border else c,width=border)
def xy(r,what='pivot'):return ((X+r[what+'_x'])*Z,(Y-r[what+'_up'])*Z)
def compose(frames,rows):
    ground=sky(frames,rows)
    scene=Image.fromarray(np.minimum(np.array(ground),cutouts(frames,rows)[:,:,None]))
    return scene

def trace(scene,rows,full=True):
    im=scene.copy()
    d=ImageDraw.Draw(im,'RGBA')
    pts=[xy(r) for r in rows]
    # Trace is transcribed in time order including any change of horizontal direction.
    if full:
        hh=xy(rows[868-LO],'symbol')[1]
        d.line([0,hh,W*Z,hh],red+'df',4)
        for r in rows:
            if not r['cutout']:continue
            u,v=xy(r,'symbol')
            rr=6.5*Z
            d.ellipse((u-rr,v-rr,u+rr,v+rr),'#00000000','#f4faff85',3)
            for a in (0,180,-90):
                c=np.deg2rad(a-r['level_ccw_deg'])
                d.line([(u+m*Z*np.cos(c),v+m*Z*np.sin(c)) for m in (6.5,12)],'#f4faff85',3)
            dot(d,(u,v),4,ink)
        txt(d,52,55,'Aircraft symbol   /   red guide at frame 868',37,'#ffbcc4',True,'lm',2)
        txt(d,W*Z-55,55,'Later frames run to the left',37,ink,True,'rm',2)
    d.line(pts,'#05121ba0',6)
    d.line(pts,cyan,3)
    for p in pts:dot(d,p,3.7,cyan,1)
    if full:
        for frame in (1017,976,925,900,868,831,797,757,717):
            u,v=pts[frame-LO]
            c=gold if frame in (868,925) else cyan
            dot(d,(u,v),9,c,2)
            d.line([(u,v+13),(u,563)],c,3)
            txt(d,u,599,str(frame),40,c,True,'mm',2)
        txt(d,50,1068,'Cyan dots mark the pivot in all 301 frames. Black images are ten frames apart.',39,ink,True,'lm',3)
        txt(d,W*Z-50,1068,'Equal scale on both axes',36,muted,True,'rm',2)
    return im

def tile(rows,scene,mode):
    # One undistorted panorama and its magnified vertical movement, plotted against time.
    w=W*Z
    board=Image.new('RGB',(w,2200),bg)
    d=ImageDraw.Draw(board)
    txt(d,65,70,'GIMBAL     /     CLOUD PANORAMA                                     '+MODES[mode].upper(),40,cyan,True)
    txt(d,w-60,70,'FRAMES   717 – 1017',43,ink,True,'rm')
    board.paste(trace(scene,rows),(0,145))
    txt(d,65,1368,'Vertical movement relative to the clouds',59,ink,True)
    txt(d,w-68,1368,'Time runs left to right below',39,muted,True,'rm')
    txt(d,65,1452,'Rise in original pixels from frame 868',40,muted)
    for x,s,c in [(1220,'Image pivot',cyan),(1770,'Black centroid',gold),(2460,'Aircraft symbol',ink)]:
        d.line([(x,1452),(x+76,1452)],c,6)
        txt(d,x+100,1452,s,40,c,True)
    def xx(i):return 165+(w-290)*(i-LO)/(HI-LO)
    def yy(y):return 1835-19*y
    d.rectangle((xx(868),1510,xx(925),2020),'#23343c')
    for i in [-8,-4,0,4,8,12,16]:
        d.line([(xx(LO),yy(i)),(xx(HI),yy(i))],grid if i else '#748896',3)
        txt(d,126,yy(i),str(i),35,muted,False,'rm')
    for n in [717,750,780,810,831,850,868,900,925,950,976,996,1017]:
        col=gold if n in [868,925] else muted
        d.line([(xx(n),1510),(xx(n),2020)],grid,2)
        txt(d,xx(n),2066,str(n),36,col,True,'mm')
    for key,color in [('symbol',ink),('object',gold),('pivot',cyan)]:
        b=rows[868-LO][key+'_up']
        pts=[(xx(r['frame']),yy(r[key+'_up']-b)) for r in rows]
        d.line(pts,color,5,joint='curve')
        if key=='pivot':
            for p in pts:dot(d,p,4,color)
        for n in [868,925]:
            dot(d,pts[n-LO],10,color,2)
    end=rows[925-LO]['pivot_up']
    txt(d,65,2152,f'Frames 868–925   /   The pivot rises {end:.2f} px during the main rotation.',39,gold,True)
    txt(d,w-65,2152,'All three traces use the same cloud registration.',37,muted,False,'rm')
    return board

def comparison(sets,stats):
    w=W*Z
    board=Image.new('RGB',(w,2760),bg)
    d=ImageDraw.Draw(board,"RGBA")
    txt(d,60,66,'GIMBAL     /     KATANA PANORAMAS',40,cyan,True)
    txt(d,w-60,66,'301 FRAMES     /     717–1017',40,muted,True,'rm')
    txt(d,56,172,'How much does the pivot path depend on leveling?',74,ink,True)
    txt(d,60,271,'Time runs right to left. Each strip uses the same cloud matches, the same scale and the same origin at frame 868.',42,muted)
    for j,(name,label) in enumerate(MODES.items()):
        rows,scene=sets[name]
        y=384+353*j
        txt(d,60,y,label,47,tints[j],True)
        txt(d,1520,y,'Full clip    ↓  '+f"{stats[stats['method']==name][0]['full_drop_deg']:.3f}°",39,muted,False,'rm')
        txt(d,2440,y,'Frames 717–1017    ↑  '+f"{rows[-1]['pivot_up']-rows[0]['pivot_up']:.2f} px",39,ink,False,'rm')
        txt(d,w-60,y,'Frames 868–925    ↑  '+f"{rows[925-LO]['pivot_up']:.2f} px",40,tints[j],True,'rm')
        traceimg=trace(scene,rows,False)
        board.paste(traceimg.crop((0,Y*Z-135,w,Y*Z+135)),(0,y+45))
        # Origin at 868. Show the dotted reference and the two ends of the turn.
        for x in range(0,w,30):
            d.line([(x,y+180),(x+14,y+180)],'#b0c6d67a',2)
        for f in (868,925):
            u,v=xy(rows[f-LO])
            v+=y+180-Y*Z
            dot(d,(u,v),10,gold,2)
            d.line([(u,v-11),(u,y+98)],gold,3)
            txt(d,u,y+75,str(f),34,gold,True,'mm',2)
    txt(d,60,1848,'Pivot height above frame 868',53,ink,True)
    txt(d,w-65,1848,'Original pixels    /    Time runs left to right',41,muted,False,'rm')
    def xx(i):return 155+(w-275)*(i-LO)/(HI-LO)
    def yy(v):return 2260-30*v
    d.rectangle((xx(868),1910,xx(925),2510),'#26383f')
    for v in [-8,-4,0,4,8]:
        d.line([(xx(LO),yy(v)),(xx(HI),yy(v))],grid if v else '#8aa1b0',3)
        txt(d,120,yy(v),str(v),37,muted,False,'rm')
    for n in [717,750,780,810,831,850,868,900,925,950,976,996,1017]:
        d.line([(xx(n),1910),(xx(n),2510)],grid,2)
        txt(d,xx(n),2560,str(n),40,gold if n in [868,925] else muted,True,'mm')
    for j,name in enumerate(MODES):
        pts=[(xx(r['frame']),yy(r['pivot_up'])) for r in sets[name][0]]
        d.line(pts,tints[j],6,joint='curve')
        dot(d,pts[925-LO],10,tints[j],2)
        u=[90,864,1800,2500][j]
        d.line([(u,2680),(u+68,2680)],tints[j],8)
        txt(d,u+90,2680,MODES[name],41,tints[j],True)
    board.save(out/'KatanaPivots.png')


def main():
    frames=decode()
    table=compute(frames)
    sets={}
    stats=np.genfromtxt(out/'pivot-intervals.csv',delimiter=',',names=True,encoding='utf-8',dtype=None)
    for name in MODES:
        rows=[r for r in table if r['method']==name]
        scene=compose(frames,rows)
        sets[name]=rows,scene
        for kind,result in [('Objects',scene),('Trace',trace(scene,rows,False)),('Pivot',tile(rows,scene,name))]:
            result.save(out/(kind+'-'+name+'.png'))
    comparison(sets,stats)
if __name__=='__main__':main()
