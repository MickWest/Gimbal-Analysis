"""Animate the four Katana registrations. Each moving cutout is from its own WMV picture."""
import sys
import subprocess as sp
from PIL import Image,ImageDraw
import numpy as np
from pivot_plot import W,Z,Y,patch,sky,dot,txt,xy,MODES,compute,decode,LO,HI,tints,bg,ink,muted,gold,cyan,out
FRAMES={717:48,925:85,996:70,1017:115}
WIDTH=1920
HEIGHT=1080
TARGET=1820
BAND=140
TOP=147
STEP=209
FACTOR=TARGET/(Z*W)

def main():
    preview='--preview' in sys.argv
    original=decode()
    table=compute(original)
    groups=[]
    for name in MODES:
        rows=[r for r in table if r['method']==name]
        strip=np.array(sky(original,rows).convert("L"))
        groups.append((rows,strip))
    if not preview:
        proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
            '-s','1920x1080','-framerate','30000/1001','-i','-','-an','-c:v','libx264',
            '-preset','fast','-threads','4','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',
            str(out/'KatanaPivots.mp4')],stdin=sp.PIPE)
    for i in range(LO,HI+1):
        f=i-LO
        im=Image.new('RGB',(WIDTH,HEIGHT),bg)
        d=ImageDraw.Draw(im,'RGBA')
        txt(d,50,43,'GIMBAL    /    KATANA PANORAMAS    /    HALF SPEED',23,cyan,True)
        txt(d,48,94,'One sequence, four ways of leveling the picture',43,ink,True)
        txt(d,1870,43,f'FRAME   {i}   /   1017',27,ink,True,'rm')
        txt(d,1870,94,'Height change since frame 868',24,muted,False,'rm')
        for j,(rows,strip) in enumerate(groups):
            r=rows[f]
            x,y,stamp=patch(original[i-1],r)
            # Temporarily paste the current target. Leave only every tenth cutout behind.
            pos=strip[y:y+44*Z,x:x+44*Z]
            copy=pos.copy()
            np.minimum(pos,stamp,out=pos)
            top=TOP+STEP*j
            y0=top+46
            center_y=Y*Z
            half=round(BAND/FACTOR/2)
            piece=Image.fromarray(strip[center_y-half:center_y+half]).resize((TARGET,BAND),Image.Resampling.LANCZOS)
            im.paste(piece,(50,y0))
            if not r['cutout']:pos[:]=copy
            p=r['pivot_up']
            v=r['object_up']-rows[868-LO]['object_up']
            txt(d,50,top+13,MODES[r['method']],28,tints[j],True)
            txt(d,1400,top+13,f'Pivot   {p:+.2f} px',26,cyan,True,'rm')
            txt(d,1870,top+13,f'Dark centroid   {v:+.2f} px',26,gold,True,'rm')
            def point(r,which='pivot'):
                u,v=xy(r,which)
                return round(50+(u+.5)*FACTOR-.5),round(y0+(v-center_y+half+.5)*BAND/(half*2)-.5)
            for xx in range(50,1860,18):
                d.line([(xx,y0+BAND//2),(xx+8,y0+BAND//2)],'#b9c6ce90',1)
            # Show both measured trails with a larger dot on the current frame.
            for k,color in [('object',gold),('pivot',cyan)]:
                pts=[point(a,k) for a in rows[:f+1]]
                if len(pts)>1:
                    d.line(pts,bg,4,joint='curve')
                    d.line(pts,color,2,joint='curve')
                if k=='pivot':
                    for u in pts:dot(d,u,2,cyan)
                dot(d,pts[-1],6,color,1)
            u,v=point(r)
            d.polygon([(u-8,y0+8),(u+8,y0+8),(u,y0+19)],cyan)
        note='Clouds aligned   /   One new cutout every ten frames   /   One pivot position per frame   /   Time runs right to left'
        if i==925: note='90% rotation crossing. The two aircraft attitude models differ by 0.16 px in pivot rise.'
        if i==996: note='Since frame 976, the projected pivot has dropped 5.41 px. The dark centroid has dropped only 0.37 px.'
        if i==1017: note='The brief loop on the left belongs to the image pivot. The dark shape follows a different path.'
        txt(d,50,1022,note,26,ink,True)
        if i in (717,868,900,925,996,1017): im.save(out/f'pivot-{i}.png')
        if not preview:
            frame=im.tobytes()
            for _ in range(FRAMES.get(i,2)):
                proc.stdin.write(frame)
    if not preview:
        proc.stdin.close()
        assert proc.wait()==0

if __name__=='__main__':main()
