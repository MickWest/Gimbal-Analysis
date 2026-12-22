"""Exploratory moment test. Run at case root as python3 scripts/strip.py > out/strip.csv.
Uses local/GIMBAL.wmv and data/display.csv. CSV to stdout, diagnostics to stderr.
u = long, v = short (downward) in each principal-axis frame. No pod telemetry.
"""
import csv
import subprocess
import sys
import cv2 as cv
import numpy as np
from scipy.optimize import least_squares

raw = subprocess.check_output([
    'ffmpeg', '-cpuflags', '0', '-v', 'error', '-i', 'local/GIMBAL.wmv', '-map', '0:v:0',
    '-fps_mode', 'passthrough', '-vf', 'crop=96:76:272:202', '-pix_fmt', 'gray',
    '-f', 'rawvideo', '-'])
frames = np.frombuffer(raw, np.uint8).reshape(1031, 76, 96)
with open('data/display.csv') as f:
    az = np.array([float(r['azimuth_deg']) for r in csv.DictReader(f)])
assert az.shape == (1031,)
black = [(385,450), (475,535), (565,595), (600,715), (730,815),
         (835,855), (890,980), (940,980), (1004,1030)]
white = [(20,130), (230,340), (345,370)]
# Shape training excludes both gaps. Choices reflect prior inspection of this clip.
fit_blocks = [(385,715), (730,815), (890,980), (1004,1030)]
gaps = [(816,889), (981,1003)]
K = 2.35  # effective radius in undeformed short-axis SDs, chosen with results in view

def measure(frame, cut, dark):
    mask = frame <= cut if dark else frame >= cut
    n, labels, stats, centers = cv.connectedComponentsWithStats(mask.astype('uint8'), connectivity=8)
    j = max((i for i in range(1,n) if np.linalg.norm(centers[i]-[48,38]) < 14),
            key=lambda i: stats[i,4])
    xy = np.argwhere(labels == j)[:,::-1] - centers[j]
    cov = xy.T @ xy / len(xy)
    eig, Q = np.linalg.eigh(cov)
    u = xy @ Q[:,1] * np.sign(Q[0,1])
    v = xy @ Q[:,0] * np.sign(Q[1,0])
    cap = v[abs(u)<1.8]
    # Rough total tip span in the central strip with half a pixel on each edge.
    half = (np.ptp(cap)+1)/2
    sx, sy = np.sqrt(eig[::-1])
    angle = .5*np.arctan2(2*cov[0,1],cov[0,0]-cov[1,1])
    return (len(xy),angle,sx/sy,sy,half/sy,cap.max()+cap.min(),np.mean((v/sy)**3),
            np.mean((u/sx)**2*(v/sy)),np.mean((u/sx)*(v/sy)**2),np.mean((u/sx)**3))

def intersect(pairs, ind):
    return np.logical_or.reduce([(ind >= a) & (ind <= b) for a,b in pairs])

def matrix_angle(t):
    c, s = np.cos(t), np.sin(t)
    return np.stack([np.stack([c,-s],-1),np.stack([s,c],-1)],-2)

def predict(p, phi, m, k=K):
    # Fixed-area base, variance ratio r**2. Shift fraction m/(2k) from -k to +k.
    # Pre- and post-shift use the same physical area. Central v variance falls by m**2.
    r, g, axis = p
    h = 1-m*m
    rl = r/np.sqrt(h)
    # Fixed oblique stretch exp(+g),exp(-g), after rotation. Use observed angle phi.
    # Inverse-stretch the unit-determinant observed covariance with unknown ratio R.
    # trace = A*R + B/R = rl + 1/rl. Use elongated root.
    cc = np.cos(2*(phi-axis))
    A = np.cosh(2*g) - np.sinh(2*g)*cc
    B = 2*np.cosh(2*g) - A
    trace = rl + 1/rl
    R = (trace + np.sqrt(trace*trace - 4*A*B))/(2*A)
    inv = matrix_angle(axis) @ np.diag([np.exp(-g),np.exp(g)]) @ matrix_angle(-axis)
    # Advection of higher moments: unwarp observed SD axes to infer the rotation
    # of the standardized coordinates, which can differ from the measured angle.
    Z = inv @ matrix_angle(phi) * np.column_stack([np.sqrt(R),1/np.sqrt(R)])[:,None,:]
    C = Z @ Z.transpose(0,2,1)
    theta = .5*np.arctan2(2*C[:,0,1], C[:,0,0]-C[:,1,1])
    theta += np.pi*(np.cos(theta-phi)<0)
    W = matrix_angle(-theta) @ Z / np.column_stack([np.sqrt(rl),1/np.sqrt(rl)])[:,:,None]
    assert np.max(np.abs(W @ W.transpose(0,2,1) - np.eye(2)))<1e-8
    # Standardized unwarped moments D=E[u^2 v], S=E[v^3].
    D = -m/np.sqrt(h)
    S = ((k*k-3)*m + 2*m**3)/h**1.5
    def moment(i,j,t):
        a,b,c,d = W[:,0,:], W[:,1,:], D, S
        return (d*b[:,i]*b[:,j]*b[:,t] +
                c*(a[:,i]*a[:,j]*b[:,t]+a[:,i]*b[:,j]*a[:,t]+b[:,i]*a[:,j]*a[:,t]))
    return R, moment(1,1,1), moment(0,0,1), moment(0,1,1), moment(0,0,0)

def run(dark, cut, p=None):
    ind = np.arange(385,1031) if dark else np.arange(2,371)
    area, phi, ratio, sy, half, tip, S, D, E, L = np.array(
        [measure(frames[i],cut,dark) for i in ind]).T
    train = intersect(fit_blocks,ind)
    check = intersect(gaps,ind)
    # Three rounded choices by eye for growth, using displayed azimuth as a proxy.
    m = .10*np.clip((34-abs(az[ind]))/26,0,1)
    if p is None:
        def loss(v):
            return (predict(v,phi,m)[0] - ratio)[train]
        p = least_squares(loss,[2,.05,1.1],bounds=([1.7,0,0],[2.6,.09,np.pi])).x
        print('r g axisDeg',*p[:2],np.degrees(p[2]),file=sys.stderr)
    R, s, d, e, l = predict(p,phi,m)
    if cut==30:
        for subset in (train,check):
            print('ratio RMS, S RMS, D RMS, E RMS, L RMS over',sum(subset),'frames',
                  *(np.sqrt(np.mean((x[subset]-y[subset])**2)) for x,y in
                    [(R,ratio),(s,S),(d,D),(e,E),(l,L)]),file=sys.stderr)
    # Crude uniform rectangular transfer strips, 3.6 px effective width.
    # Ignore small tilt of the transferred patches and use observed v SD for scale.
    for a,b in (black if dark else white):
        j = (ind >= a) & (ind <= b)
        def med(x):return np.median(x[j])
        values = [med(x) for x in [az[ind],np.degrees(phi),area,ratio,R,sy,half,
                                   S,s,D,d,E,e,L,l,m,area*m/(2*K),tip,area*m/(K*3.6)-2*m*sy]]
        out.writerow([cut,a,b,'black' if dark else 'white',*np.round(values,5)])
    return p

out = csv.writer(sys.stdout,lineterminator='\n')
out.writerow('cut first last hot az_deg axis_deg area_px ratio ratio_model short_sd_px half_span_sd skew skew_model uuv uuv_model uvv uvv_model uuu uuu_model shift_sd transfer_px tip_diff_px strip_approx_px'.split())
params=run(True,30)
for cut in [15,47]:
    run(True,cut,params)
for cut in [40,90,115]:
    run(False,cut,params)
