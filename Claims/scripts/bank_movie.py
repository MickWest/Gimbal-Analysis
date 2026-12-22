"""Render the bank-only control and the cloud and level-jet comparisons. Run from the repo root."""
from pathlib import Path
from functools import lru_cache
import subprocess as sp
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from redline import cv,center,decode,out
from bank_rise import measure,FIRST,LAST,RADIUS

W,H=1920,1080
S=2   # Render linework and text on a finer grid so subpixel shifts remain visible.
def scale(p):
    return tuple(round(S*x) for x in p)
class Draw:
    def __init__(self,im):self.draw=ImageDraw.Draw(im,"RGBA")
    def line(self,points,fill,width,joint=None):
        self.draw.line([scale(p) for p in points],fill=fill,width=S*width,joint=joint)
    def polygon(self,points,fill):
        self.draw.polygon([scale(p) for p in points],fill=fill)
    def ellipse(self,box,fill,outline,width):
        self.draw.ellipse(scale(box),fill=fill,outline=outline,width=S*width)
    def rectangle(self,box,fill=None,outline=None,width=1):
        self.draw.rectangle(scale(box),fill=fill,outline=outline,width=S*width)
    def text(self,p,*args,**kw):
        self.draw.text(scale(p),*args,**kw)
def finish(im):
    return Image.fromarray(cv.resize(np.asarray(im),(W,H),interpolation=cv.INTER_AREA))
records={r["frame"]:r for r in measure() if r["method"]=="bank"}
record0=records[FIRST]
frames=decode()[FIRST-1:LAST].copy()
bg="#0a1623"
panel="#102333"
grid="#23394b"
muted="#a9bed0"
white="#f4f8fa"
gold="#ffcc6f"
cyan="#64e3db"
rose="#ff6673"
slate="#637f93"
blue="#91baff"
@lru_cache(None)
def font(sz,bold):
    p=Path("/System/Library/Fonts/Supplemental")/("Arial Bold.ttf" if bold else "Arial.ttf")
    return ImageFont.truetype(str(p) if p.exists() else "DejaVuSans"+("-Bold" if bold else "")+".ttf",sz)

def txt(x,y,s,sz=28,col=white,b=False,anc="lm",shadow=False):
    d.text((x,y),s,fill=col,font=font(sz*S,b),anchor=anc,stroke_width=2*S if shadow else 0,stroke_fill=bg)
def line(u,v,c,w=2):
    d.line([u,v],fill=c,width=w)
def dot(x,y,r,c,fill=True,thick=2):
    d.ellipse((x-r,y-r,x+r,y+r),fill=c if fill else None,outline=c,width=thick)
def dash(u,v,c,width=2,spacing=13,length=6):
    a,b=np.array(u),np.array(v)
    distance=np.linalg.norm(b-a)
    if distance<1:return
    direction=(b-a)/distance
    for r in np.arange(0,distance,spacing):
        line(tuple(a+direction*r),tuple(a+direction*min(distance,r+length)),c,width)
def arc(px,py,r,deg0,deg1,c,w):
    # From straight up toward upper left.
    a=np.deg2rad(np.linspace(deg0,deg1,121))
    d.line(list(zip(px-r*np.sin(a),py-r*np.cos(a))),c,width=w,joint="curve")
def arrow(x0,y0,x1,y1,c,size=10):
    p=np.array([x0,y0])
    v=np.array([x1,y1])-p
    L=np.linalg.norm(v)
    if L<2: return
    a=v/L
    o=np.array([-a[1],a[0]])
    size=min(L*.42,size)
    line((x0,y0),(x1,y1),c,3)
    for p0,j in [(p,1),(p+v,-1)]:
        d.polygon([tuple(p0),tuple(p0+j*a*size+.55*size*o),tuple(p0+j*a*size-.55*size*o)],fill=c)
def cross(x,y,c):
    dot(x,y,13,c,False,3)
    for dx,dy in [(1,0),(0,1)]:
        for q in (-1,1):
            line((x+dx*q*8,y+dy*q*8),(x+dx*q*24,y+dy*q*24),c,3)
    dot(x,y,3,c)
def val(v):
    return f"{v:+.2f}" if abs(v)>.00499 else "0.00"

def plate(f,real,setup=None):
    global page,d
    row=records[f]
    bank=row["bank_deg"]
    angle=bank if setup is None else setup*bank
    rise=row["ring_residual"] if real else 0.
    total=rise+row["ring_rotation"]
    page=Image.new("RGB",(S*W,S*H),bg)
    d=Draw(page)
    head="02    CLOUD COMPARISON     /     ONE-THIRD SPEED" if real else "01    FIXED ELEVATION     /     QUARTER SPEED"
    if setup is not None:head="THE ORIGINAL DISPLAY     /     FRAME 868 HELD"
    txt(59,44,"GIMBAL    /    "+head,24,cyan,True)
    txt(57,105,("What remains after correcting for rotation?" if real else ("The aircraft symbol sits above the pivot" if setup is not None else "The aircraft symbol rises at fixed elevation")),49,white,True)
    txt(1860,48,f"FRAME   {f}   /   {LAST}",28,white,True,"rm")
    txt(1860,104,f"Left bank   {bank:.2f}°",32,gold,True,"rm")
    lx,ty,lw,ph=60,201,840,525
    rx,rw=926,934
    txt(lx,170,"GIMBAL footage",29,white,True)
    sub="Vertical shift from cloud matching" if real else "Center held fixed"
    if setup is not None:sub="Original orientation" if setup==0 else "Leveling the first frame"
    txt(lx+lw,170,sub,25,muted,False,"rm")
    txt(rx,170,"Aircraft symbol",29,white,True)
    txt(rx+rw,170,"6.5× enlargement   /   equal scale",25,muted,False,"rm")
    # The actual source moves in this crop. No camera translation enters the
    # control. In part 2 vertical translation is recovered from cloud matches.
    zoom=2.48
    ox,oy=lw*.55,ph*.555
    m=cv.getRotationMatrix2D(tuple(center),angle,zoom)
    m[:,2]+=np.array([ox,oy-zoom*rise])-center
    crop=cv.warpAffine(frames[f-FIRST],m*S,(lw*S,ph*S),flags=cv.INTER_LINEAR)
    page.paste(Image.fromarray(crop),scale((lx,ty)))
    px,py=lx+ox,ty+oy-zoom*rise
    rad=np.deg2rad(angle)
    dx,dy=-RADIUS*np.sin(rad),-RADIUS*np.cos(rad)
    cx,cy=px+zoom*dx,py+zoom*dy
    redy=ty+oy-record0["ring_height"]*zoom
    if setup is None:
        line((lx,redy),(lx+lw-1,redy),rose+"cc",3)
        txt(lx+20,redy-24,"Frame 868",22,"#ff98a1",True,"lm",True)
        line((cx-7,cy),(cx+7,cy),gold,3)
        line((cx,cy-7),(cx,cy+7),gold,3)
        dash((px+32,py),(px+98,py),cyan,2,9,5)
        txt(px+105,py,"Center",23,cyan,True,"lm",True)
        cross(px,py,cyan)
    else:
        dot(cx,cy,24,gold,False,3)
        dash((cx,cy+26),(px,py),gold,2)
        cross(px,py,cyan)
        txt(px+35,py,"Center",23,cyan,True,"lm",True)
    # Right-hand construction. A fixed 59-pixel radius, with the same scale on
    # both axes. A second independent vertical component is enabled only in part 2.
    d.rectangle((rx,ty,rx+rw-1,ty+ph-1),fill=panel)
    z=6.5
    vx,base=1485,671
    vy=base-z*rise
    for x in range(vx-520,vx+370,40):
        line((x,ty+1),(x,ty+ph-1),grid,1)
    for y in range(base-440,base+43,40):
        line((rx+1,y),(rx+rw-1,y),grid,1)
    x0=vx+z*record0["ring_x"]
    y0=base-z*record0["ring_height"]
    x,y=vx+z*dx,vy+z*dy
    rr=RADIUS*z
    # Diagram uses the precise ring location, with shortened spokes so they
    # fit in the crop throughout the transition.
    dash((vx,ty+16),(vx,base),slate,2)
    if setup is None:
        line((rx,y0),(rx+rw-1,y0),rose,3)
        txt(rx+20,y0+31,"Frame 868",22,rose,True)
        if row["ring_rotation"]>.09 or rise>.15:
            dot(x0,y0,rr*6.5/59,slate,False,2)
            dot(x0,y0,5,rose)
            dash((x0,y0),(vx,base),slate,2)
    if real:dash((rx+22,base),(rx+rw-18,base),slate,2)
    arc(vx,vy,rr,0 if setup is not None else 22,54,"#527287",2)
    if setup is None:
        arc(vx,vy,rr,bank,record0["bank_deg"],gold,5)
    arc(vx,vy,127,0,angle,gold,3)
    line((vx,vy),(x,y),gold,3)
    # Schematic ring. The center follows the measured offset without y-axis amplification.
    dot(x,y,6.5*z,gold,False,5)
    for theta in (-90,0,180):
        a=np.deg2rad(theta-angle)
        dx2,dy2=np.cos(a),np.sin(a)
        line((x+6.5*z*dx2,y+6.5*z*dy2),(x+12*z*dx2,y+12*z*dy2),gold,5)
    dot(x,y,8,gold)
    cross(vx,vy,cyan)
    txt(vx+38,vy,"Image center",26,cyan,True)
    txt(vx+38,vy+34,("Fixed height" if not real else f"{val(rise)} px vs. clouds"),22,muted)
    if setup is None:txt(vx-49,vy-162,f"{angle:.2f}°",24,gold,True,"mm",True)
    tx0,ty0=vx-172,vy-138
    if setup is None:
        txt(tx0-9,ty0-1,"59 px",25,white,True,"rm",True)
        line((tx0,ty0),(vx+z*dx*.44,vy+z*dy*.44),muted,2)
        rise_color=white if real else gold
        if abs(y-y0)>2:
            line((x+10,y),(1578,y),rise_color,2)
            arrow(1578,y0,1578,y,rise_color,10)
        txt(1607,280,val(total)+" px",39,rise_color,True)
        txt(1607,325,"Ring center vs. red",22,muted)
        txt(1550,421,"Ring height",23,muted)
        txt(1550,459,f"{-dy:.2f} px",35,white,True)
        txt(1550,497,"above the center",22,muted)
    else:
        txt(1550,437,"Leveling angle",23,muted)
        txt(1550,482,f"{angle:.2f}°",34,gold,True)
        txt(1033,482,"59 px",36,white,True)
        line((1143,482),(vx+z*dx*.5,vy+z*dy*.5),muted,2)
    d.rectangle((rx,ty,rx+rw-1,ty+ph-1),outline=grid,width=2)
    if setup is not None:
        txt(60,802,"Follow the center of the little aircraft symbol",34,white,True)
        txt(60,861,"The gold circle marks the aircraft symbol. The two long horizon bars show a 38.93° left bank.",30,muted)
        txt(60,919,"The ring center swings around the pivot at a fixed radius of 59 pixels.",30,gold,True)
        line((60,1008),(1860,1008),grid,2)
        txt(59,1042,"The red guide marks the starting height after leveling.",25,white)
        txt(1860,1042,"GIMBAL.wmv   /   Bank from horizon arms",21,muted,False,"rm")
        return finish(page)
    # Lower trace. At frame 868 the ring center and the red guide coincide.
    x1,x2,top,bot=118,1220,812,959
    txt(60,773,"Rise from frame 868",29,white,True)
    txt(1221,773,"Original pixels",23,muted,False,"rm")
    ymax=8 if real else 5
    def gx(i):return x1+(i-FIRST)/(LAST-FIRST)*(x2-x1)
    def gy(v):return bot-(bot-top)*v/ymax
    for n in range(0,ymax+1,2 if real else 1):
        line((x1,gy(n)),(x2,gy(n)),grid,1)
        txt(x1-18,gy(n),str(n),21,muted,False,"rm")
    for n in (868,880,891,900,915,925):
        line((gx(n),top),(gx(n),bot),grid,1)
        txt(gx(n),bot+25,str(n),22,muted,False,"mm")
    line((x1,bot),(x2,bot),rose,2)
    keys=[("ring_rotation",gold)]
    if real:keys=[("ring_observed",white),("ring_rotation",gold),("ring_residual",cyan)]
    for key,c in keys:
        linepts=[(gx(j),gy(records[j][key])) for j in range(FIRST,LAST+1)]
        d.line(linepts,fill=c+"46",width=3)
        if f>FIRST:d.line(linepts[:f-FIRST+1],fill=c,width=5,joint="curve")
    line((gx(f),top-2),(gx(f),bot),muted,2)
    for key,c in keys:dot(gx(f),gy(row[key]),7,c)
    line((1270,768),(1270,987),grid,2)
    txt(1311,775,("Cloud-relative rise" if real else "Fixed elevation"),28,white,True)
    if real:
        for j,(s,k,c) in enumerate([("Ring center","ring_observed",white),
                                     ("From rotation","ring_rotation",gold),
                                     ("Remaining rise","ring_residual",cyan)]):
            yy=837+j*57
            txt(1311,yy,s,26,c)
            txt(1856,yy,val(row[k])+" px",33,c,True,"rm")
    else:
        for j,(s,v,c) in enumerate([("Ring height at 868",record0["ring_height"],muted),
                                     ("Current height",row["ring_height"],white),
                                     ("Rotation alone",row["ring_rotation"],gold)]):
            yy=837+j*57
            txt(1311,yy,s,26,c)
            txt(1856,yy,((val(v) if j==2 else f"{v:.2f}")+" px"),33,c,True,"rm")
    line((60,1008),(1860,1008),grid,2)
    if real:note="Cloud-relative displacement depends on leveling and parallax. It cannot establish a physical climb."
    else:note="The red line stays at the ring’s starting height. As the bank decreases, the ring swings upward."
    txt(59,1042,note,25,white)
    txt(1860,1042,"GIMBAL.wmv   /   Bank from horizon arms",21,muted,False,"rm")
    return finish(page)

def parallax_plate(f):
    global page,d
    row=samples[f]
    page=Image.new("RGB",(S*W,S*H),bg)
    d=Draw(page)
    txt(59,44,"GIMBAL    /    03    CLOUD PARALLAX     /     QUARTER SPEED",24,cyan,True)
    txt(57,105,"A level jet can rise against the clouds",49,white,True)
    txt(1860,48,f"FRAME   {f}   /   {LAST}",28,white,True,"rm")
    txt(1860,104,"Fixed field of view    0.35° over 428 px",27,muted,False,"rm")
    lx,ty,lw,ph=60,201,840,525
    rx,rw=926,934
    txt(lx,170,"GIMBAL footage",29,white,True)
    txt(lx+lw,170,"Aligned on the clouds",25,muted,False,"rm")
    txt(rx,170,"Model   /   change from frame 868",29,white,True)
    txt(rx+rw,170,"Vertical motion enlarged",25,muted,False,"rm")
    # Actual scene translates across a fixed cloud background.
    zoom=2.71
    ox,oy=555,151
    m=cv.getRotationMatrix2D(tuple(center),row["level_deg"],zoom)
    m[:,2]+=np.array([ox-zoom*records[f]["center_left"],oy-zoom*row["center_up"]])-center
    crop=cv.warpAffine(frames[f-FIRST],m*S,(lw*S,ph*S),flags=cv.INTER_LINEAR)
    page.paste(Image.fromarray(crop),scale((lx,ty)))
    x=lx+ox-zoom*records[f]["center_left"]
    y=ty+oy-zoom*row["center_up"]
    cross(x,y,cyan)
    dash((x+26,y),(x+63,y),cyan)
    txt(x+72,y,"Image center",22,cyan,True,"lm",True)
    # Mark the subregion tracked in the 150 x 75 direct-template control.
    for u in (-1,1):
        for v in (-1,1):
            xx=lx+ox+zoom*(-30.5+75*u)
            yy=ty+oy+zoom*(94+37.5*v)
            line((xx,yy),(xx-u*31,yy),blue,3)
            line((xx,yy),(xx,yy-v*26),blue,3)
    txt(lx+ox-30.5*zoom,ty+oy+zoom*56.5-20,"Cloud reference",23,blue,True,"mm",True)
    d.rectangle((rx,ty,rx+rw-1,ty+ph-1),fill=panel)
    jet,cloud=1153,1633
    for pos,name,detail,col in [(jet,"Level jet","30 NM   /   350 kt",gold),
                                (cloud,"Cloud layer","59.5 NM   /   15,000 ft",blue)]:
        txt(pos,247,name,31,col,True,"mm")
        txt(pos,290,detail,25,white,False,"mm")
    zero=376
    for n in range(4):
        yy=zero+62*n
        dash((rx+30,yy),(rx+rw-30,yy),slate if n==0 else grid,2)
        txt(rx+22,yy,f"{-n}",20,muted,False,"rm")
    jy=zero-62*row["jet_elevation"]
    cy=zero-62*row["cloud_reference"]
    # Independent angular displacement from each starting ray, in source pixels.
    d.polygon([(jet+a,jy+b) for a,b in [
        (-69,3),(-52,-6),(-17,-8),(16,-36),(31,-36),(12,-7),(48,-5),
        (60,-23),(68,-23),(63,1),(73,6),(46,8),(14,9),(33,27),(17,27),
        (-13,9),(-51,9)]],gold)
    for u,v,r in [(-39,0,18),(-18,-12,23),(5,-12,30),(36,-3,21),(52,6,12)]:
        dot(cloud+u,cy+v,r,blue)
    d.rectangle((cloud-39,cy-1,cloud+52,cy+18),fill=blue)
    for pos,yy,value,col in [(jet,jy,row["jet_elevation"],gold),(cloud,cy,row["cloud_reference"],blue)]:
        txt(pos,yy+55,val(value)+" px",30,col,True,"mm",True)
    line((1230,jy),(1393,jy),gold,3)
    line((1393,cy),(1555,cy),blue,3)
    arrow(1393,jy,1393,cy,white,10)

    txt(1393,620,"Relative rise",22,muted,False,"mm")
    txt(1393,655,val(row["model_up"])+" px",35,white,True,"mm")
    a=(samples[FIRST]["jet_nm"]-row["jet_nm"])*1852
    b=(samples[FIRST]["cloud_nm"]-row["cloud_nm"])*1852
    txt(1393,693,f"Range closes by {abs(a):.0f} m to the jet and {abs(b):.0f} m to the cloud.",25,muted,False,"mm")
    txt(60,772,"Rise relative to clouds",29,white,True)
    txt(1221,772,"Original pixels",23,muted,False,"rm")
    def gx(i): return 118+(i-FIRST)/(LAST-FIRST)*1102
    def gy(v): return 938-v*37
    for n in (0,1,2,3):
        line((118,gy(n)),(1220,gy(n)),slate if n==0 else grid,2)
        txt(100,gy(n),str(n),21,muted,False,"rm")
    for n in (868,880,891,900,915,925):
        line((gx(n),802),(gx(n),963),grid,1)
        txt(gx(n),986,str(n),22,muted,False,"mm")
    line((gx(f),802),(gx(f),963),muted,2)
    for k,c in (("center_up",cyan),("model_up",gold)):
        pts=[(gx(i),gy(samples[i][k])) for i in range(FIRST,LAST+1)]
        d.line(pts,fill=c+"42",width=3)
        if f>FIRST:d.line(pts[:f-FIRST+1],fill=c,width=5,joint="curve")
        dot(gx(f),gy(row[k]),7,c)
    line((1270,768),(1270,987),grid,2)
    txt(1311,775,"After removing the symbol’s swing",27,white,True)
    for j,(s,k,c) in enumerate([("Measured center","center_up",cyan),("Level jet model","model_up",gold),
                                 ("Difference","center_minus_model",white)]):
        txt(1311,837+j*57,s,26,c)
        txt(1856,837+j*57,val(row[k])+" px",33,c,True,"rm")
    line((60,1008),(1860,1008),grid,2)
    txt(60,1041,"Both sightlines dip. The cloud drops farther, so the level jet appears to rise against it.",26,white)
    txt(1860,1041,"Bank only   /   Five-frame anchors",22,muted,False,"rm")
    return finish(page)

def outcome():
    global page,d
    page=Image.new("RGB",(S*W,S*H),bg)
    d=Draw(page)
    t=samples[LAST]
    share=t['model_up']/t['center_up']
    txt(60,55,"GIMBAL    /    FRAMES 868–925     /     1.90 SECONDS",26,cyan,True)
    txt(1860,55,"ASSUMED CAMERA SETTINGS HELD FIXED",24,muted,True,"rm")
    txt(58,132,"How large is the predicted rise compared with the video?",52,white,True)
    txt(60,212,"The aircraft symbol rose 7.83 px. Removing 4.43 px from rotation leaves the image center’s rise.",33,muted)
    d.rectangle((60,282,1860,602),fill=panel)
    txt(100,348,f"{share:.0%}",95,gold,True)
    txt(106,450,"of the pivot rise",30,white,True)
    txt(106,493,"at frame 925",30,white,True)
    left,right=510,1800
    cut=left+(right-left)*share
    txt(left,344,"Measured image center",32,cyan,True)
    txt(right,344,f"+{t['center_up']:.2f} px",35,cyan,True,"rm")
    d.rectangle((left,395,cut,463),fill=gold)
    d.rectangle((cut,395,right,463),fill=slate)
    txt(left+23,429,"Level jet against moving clouds",29,bg,True)
    txt(cut+24,429,"Gap",29,white,True)
    txt(left,519,f"+{t['model_up']:.2f} px",38,gold,True)
    txt(cut,519,f"{t['center_minus_model']:.2f} px",38,white,True)
    txt(60,683,"This ratio compares endpoints in one example.",32,white,True)
    txt(60,746,"The modeled jet sightline fell 0.69 px and the cloud reference fell 3.23 px. The actual cloud height is unknown.",29,muted)
    a,b=controls[0],controls[-1]
    txt(60,809,f"At {a['cloud_ft']:,.0f} ft the model gives +{a['model_up_px']:.2f} px. At {b['cloud_ft']:,.0f} ft it gives +{b['model_up_px']:.2f} px with the same jet and camera.",29,muted)
    txt(60,896,f"The dark shape itself rose {t['shape_up']:.2f} px. Its center moved {abs(t['shape_vs_center']):.2f} px down within the view.",30,cyan,True)
    line((60,969),(1860,969),grid,2)
    txt(60,1017,"30 NM   /   350 kt   /   Heading from the earlier horizontal fit   /   15,000 ft clouds moving at 17 kt",25,muted)
    return finish(page)


def stream(name):
    return sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
        "-s","1920x1080","-framerate","30000/1001","-i","-","-an","-c:v","libx264",
        "-preset","fast","-crf","15","-threads","4","-pix_fmt","yuv420p","-movflags","+faststart",
        str(out/(name+".mp4"))],stdin=sp.PIPE)

def main():
    global samples,controls
    from cloud_parallax import compute
    seq,controls=compute()
    samples={r["frame"]:r for r in seq if r["method"]=="bank"}
    parallax_plate(LAST).save(out/"CloudParallax.png")
    outcome().save(out/"CloudResult.png")
    for real,name in [(False,"FixedElevation"),(True,"BankRise")]:
        plate(LAST,real).save(out/(name+".png"))
    if "--preview" in sys.argv:
        for f in (868,900):parallax_plate(f).save(out/f"cloud-{f}.png")
        for name,args in [("first",(FIRST,False)),("step",(900,False)),("tilt",(FIRST,False,.45)),("raw",(FIRST,False,0.)),("final",(FIRST,False,1.))]:
            plate(*args).save(out/("bank-"+name+".png"))
        return
    streams=[stream("BankRise"),stream("FixedElevation")]
    def emit(page,count):
        buf=page.tobytes()
        for _ in range(count):
            for p in streams:p.stdin.write(buf)
    emit(plate(FIRST,False,0.),69)
    for t in np.arange(1,46)/45:
        emit(plate(FIRST,False,(1-np.cos(np.pi*t))*.5),1)
    emit(plate(FIRST,False,1.),27)
    for real,repeats in [(False,4),(True,3)]:
        emit(plate(FIRST,real),39)
        for i in range(FIRST,LAST):emit(plate(i,real),repeats)
        emit(plate(LAST,real),73 if not real else 107)
        if not real:
            p=streams.pop()
            p.stdin.close()
            assert p.wait()==0
    streams.append(stream("CloudParallax"))
    emit(parallax_plate(FIRST),60)
    for f in range(FIRST,LAST):emit(parallax_plate(f),4)
    emit(parallax_plate(LAST),90)
    emit(outcome(),210)
    for p in streams:
        p.stdin.close()
        assert p.wait()==0

if __name__=="__main__":main()
