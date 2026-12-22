"""Render a saved physical scene and shared 3D emitter field without private code.

Default output is model radiance, with no HUD, empirical target or source noise.
An optional source-frame comparison is a separate labeled panel. A target marker
is an explicit optional diagnostic, not a thermal object or optics model.
"""
import argparse,json,hashlib,subprocess
from pathlib import Path
import cv2
import numpy as np
from camera import basis,intrinsics,project,expand_scene

def sphere_components(spheres,angles,eye,K,box=(104,27,532,455)):
    x0,y0,x1,y1=box;xs=np.arange(x0,x1);ys=np.arange(y0,y1)
    camera=(spheres[:,:3]-eye)@basis(angles);radius=spheres[:,3];distance2=np.sum(camera*camera,axis=1)
    uv=camera[:,:2]/camera[:,2,None]*K[2:]+K[:2];screen_radius=radius[:,None]/np.maximum(camera[:,2,None]-radius[:,None],1)*K[2:]*1.02
    visible=(camera[:,2]>radius)&(uv[:,0]+screen_radius[:,0]>x0)&(uv[:,0]-screen_radius[:,0]<x1)&(uv[:,1]+screen_radius[:,1]>y0)&(uv[:,1]-screen_radius[:,1]<y1)
    for k in np.flatnonzero(visible):
        u,v=uv[k];rx,ry=screen_radius[k];xa=max(0,int(np.floor(u-rx-x0)));xb=min(len(xs),int(np.ceil(u+rx-x0))+1);ya=max(0,int(np.floor(v-ry-y0)));yb=min(len(ys),int(np.ceil(v+ry-y0))+1)
        xx=(xs[xa:xb][None,:]-K[0])/K[2];yy=(ys[ya:yb][:,None]-K[1])/K[3]
        along=(camera[k,0]*xx+camera[k,1]*yy+camera[k,2])/np.sqrt(1+xx*xx+yy*yy)
        impact=np.maximum(0,distance2[k]-along*along)/radius[k]**2
        yield k,(slice(ya,yb),slice(xa,xb)),np.maximum(0,1-impact)**2

def radiance(spheres,angles,eye,K):
    result=np.zeros((428,428),np.float64)
    for k,sl,kernel in sphere_components(spheres,angles,eye,K):result[sl]+=spheres[k,4]*kernel
    return result

def run(args):
    sp=Path(args.scene);fp=Path(args.cloud_field);scene=json.loads(sp.read_text());field=json.loads(fp.read_text());spheres=np.asarray(field['spheres_m'],float)
    if scene.get('valid_cloud_surface') is False:raise ValueError('Scene reports invalid matched cloud rays')
    if field.get('scene_sha256') and hashlib.sha256(sp.read_bytes()).hexdigest()!=field['scene_sha256']:raise ValueError('Cloud-field scene hash mismatch')
    if spheres.ndim!=2 or spheres.shape[1]!=5 or not np.isfinite(spheres).all() or (spheres[:,3]<=0).any() or (spheres[:,4]<0).any():raise ValueError('Expected finite Nx5 positive-radius, nonnegative-strength spheres_m')
    A,C,T,time=expand_scene(scene);K=intrinsics(scene);out=Path(args.out);out.mkdir(parents=True,exist_ok=True);png=out/'frames';png.mkdir(exist_ok=True)
    if args.target_marker and T is None:raise ValueError('Target marker requested without physical target track')
    fps=scene.get('fps',30000/1001);width=856 if args.source_frames else 428;video=out/'render.mp4';pipe=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{width}x460','-r',str(fps/args.stride),'-i','-','-an','-c:v','libx264','-threads','2','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],stdin=subprocess.PIPE)
    written=[]
    try:
        for f in range(0,len(time),args.stride):
            field_image=radiance(spheres,A[f],C[f],K);display=np.uint8(np.clip(field_image/args.radiance_white,0,1)*255)
            if args.target_marker:
                p=project(T[f],A[f],C[f],K)-[104,27]
                if np.isfinite(p).all():cv2.drawMarker(display,tuple(np.round(p).astype(int)),255,cv2.MARKER_CROSS,12,1)
            # Native coordinates permit later matching; omitted HUD is intentional.
            native=np.zeros((480,640),np.uint8);native[27:455,104:532]=display
            if f%args.png_step==0:cv2.imwrite(str(png/f'f{f:04d}.png'),native);written.append(f)
            canvas=np.zeros((460,width,3),np.uint8);offset=428 if args.source_frames else 0
            canvas[32:,offset:offset+428]=cv2.cvtColor(display,cv2.COLOR_GRAY2BGR)
            cv2.putText(canvas,'MODEL RADIANCE / 3D SPHERES',(offset+8,21),cv2.FONT_HERSHEY_SIMPLEX,.46,(240,240,240),1)
            if args.source_frames:
                source=cv2.imread(str(Path(args.source_frames)/f'f{f:04d}.png'),0)
                if source is None or source.shape!=(480,640):raise ValueError(f'Missing or wrong-size source frame {f}')
                canvas[32:,:428]=cv2.cvtColor(source[27:455,104:532],cv2.COLOR_GRAY2BGR);cv2.putText(canvas,'SOURCE DISPLAY',(8,21),cv2.FONT_HERSHEY_SIMPLEX,.46,(240,240,240),1)
            pipe.stdin.write(canvas.tobytes())
            if f%100==0:print('render',f,flush=True)
    finally:pipe.stdin.close()
    if pipe.wait():raise RuntimeError('FFmpeg failed')
    report={'scene_sha256':hashlib.sha256(sp.read_bytes()).hexdigest(),'cloud_field_sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),'frame_count':len(range(0,len(time),args.stride)),'fps':fps/args.stride,'saved_png_frames':written,'radiance_white':args.radiance_white,'target_marker':args.target_marker,'source_comparison':bool(args.source_frames),'assumptions':['Static cloud-relative emitter field.','Positive optically thin compact sphere integrals; no absorption, scattering or cloud evolution.','Source display and model radiance have different transfer functions.','No HUD, empirical target shape or detector noise in default render.']}
    (out/'render_manifest.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--scene',required=True);p.add_argument('--cloud-field',required=True);p.add_argument('--out',required=True);p.add_argument('--source-frames');p.add_argument('--target-marker',action='store_true');p.add_argument('--stride',type=int,default=1);p.add_argument('--png-step',type=int,default=5);p.add_argument('--radiance-white',type=float,default=2.0);a=p.parse_args()
    if a.stride<1 or a.png_step<1 or a.radiance_white<=0:p.error('Stride, PNG step and radiance white must be positive')
    run(a)
