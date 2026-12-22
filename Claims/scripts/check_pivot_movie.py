"""Verify the moving markers against all 1,204 source positions and decode every frame."""
import sys
from pathlib import Path
import numpy as np
import cv2 as cv

base=Path(sys.argv[1] if len(sys.argv)>1 else "out")
t=np.genfromtxt(base/'pivot.csv',names=True,delimiter=',',dtype=None,encoding='utf-8')
names=('additive','projected','streak','bank')
tables=[t[t['method']==name] for name in names]
for q in tables:
    assert np.array_equal(q['frame'],np.arange(717,1018))
    assert np.array_equal(q['frame'][q['cutout']==1],np.arange(717,1018,10))
    assert (q['wmv_zero']==q['frame']-1).all()
    assert q[151]['pivot_up']==q[151]['pivot_x']==0
    assert q['corr_after'].min()>.85 and q['corr_before'].min()>.85
    np.testing.assert_allclose(np.hypot(q['pivot_x']-q['symbol_x'],q['pivot_up']-q['symbol_up']),59,atol=.00003)
    for kind in ('Trace','Pivot','Objects'):
        img=cv.imread(str(base/(kind+'-'+q[0]['method']+'.png')))
        assert img.shape[:2]==((2200,3400) if kind=='Pivot' else (1140,3400))
        if kind=='Objects':
            for v in q[q['cutout']==1]:
                x,y=round(5*(254+v['object_x'])),round(5*(86-v['object_up']))
                assert np.min(img[y-6:y+7,x-6:x+7])<21
        if kind=='Trace':
            for v in q:
                x,y=round(5*(254+v['pivot_x'])),round(5*(86-v['pivot_up']))
                b,g,r=cv.split(img[y-3:y+4,x-3:x+4])
                assert np.any((g>190)&(b>170)&(r<135))
movie=cv.VideoCapture(str(base/'KatanaPivots.mp4'))
assert abs(movie.get(cv.CAP_PROP_FPS)-30000/1001)<.001
n=0
for i in range(717,1018):
    for a in range({717:48,925:85,996:70,1017:115}.get(i,2)):
        ok,im=movie.read()
        n+=1
        assert ok and im.shape==(1080,1920,3)
        if a:continue
        for j,q in enumerate(tables):
            v=q[i-717]
            for mark in ('pivot','object'):
                x=round(50+(254+v[mark+'_x'])*1820/680)
                y=round(263+209*j-v[mark+'_up']*1820/680)
                b,g,r=cv.split(im[y-3:y+4,x-3:x+4].astype('int16'))
                if mark=='pivot':assert np.any((g-r>58)&(b-r>52)&(g>156)),(i,mark,j)
                elif np.hypot(v['object_x']-v['pivot_x'],v['object_up']-v['pivot_up'])>3:
                    assert np.any((r-b>55)&(g-b>30)&(r>150)),(i,mark,j)
assert n==912 and not movie.read()[0]
print('Verified 912 movie frames, 1204 pivot positions and 124 cutouts in the still panoramas.')
movie.release()
