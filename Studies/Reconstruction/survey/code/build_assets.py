"""Reproducible reader-facing plots and conditional trajectory animation.
Reads only explicitly supplied results/cells/observations. Writes only --out.
"""
import argparse,csv,hashlib,io,json,os,subprocess
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/gimbal-survey-plot-cache')
os.environ.setdefault('XDG_CACHE_HOME','/tmp/gimbal-survey-font-cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

COLORS={'constant':'#2767a2','turn':'#d06816','stop_climb':'#228560'}
FAMILY={'constant':'Constant heading','turn':'Turning','stop_climb':'Stop / reversal + climb'}
CAMERA={'vector':'Vector roll law','bankpitch':'Bank-plus-pitch law','smooth6':'Vector + six roll corrections'}
MARKERS={'vector':'o','bankpitch':'s','smooth6':'^'}
RANGES=[2,4,6,8,12,20,32,50,80,120]

def valid(r):return r['admissible'].lower()=='true'
def number(r,k):return float(r[k])
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(fig,out,name):
    fig.savefig(out/(name+'.png'),dpi=160,facecolor='white');fig.savefig(out/(name+'.svg'),facecolor='white');plt.close(fig)
def footer(fig,text):fig.text(.03,.012,text,fontsize=9,color='#4b5563',va='bottom')
def xaxis(ax):
    ax.set_xscale('log');ax.set_xticks(RANGES);ax.set_xticklabels([str(x) for x in RANGES]);ax.grid(alpha=.2);ax.set_xlabel('Assumed initial slant range (nautical miles)')
def baselines(matches):
    train=[];held=[]
    for e in json.loads(Path(matches).read_text())['edges']:
        f,g=e['f0'],e['f1'];v=np.asarray(e['matches']);err=np.sum((v[:,2:4]-v[:,:2])**2,axis=1)
        if not any(lo<=h<=hi for lo,hi in [(385,515),(835,945)] for h in [f,g]):train.extend(err)
        if any(lo<=h<=hi for lo,hi in [(400,500),(850,930)] for h in [f,g]):held.extend(err)
    return float(np.sqrt(np.mean(train))),float(np.sqrt(np.mean(held)))
def figures(rows,source,baseline,out,expected):
    nominal=[r for r in rows if r['stage']=='nominal_full_factorial'];complete=f'{len(rows)} / {expected} completed configurations'+(' — provisional' if len(rows)<expected else '')
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold'})
    fig,axes=plt.subplots(3,2,figsize=(13,11),layout='constrained');fig.suptitle('How well do the conditional paths reproduce cloud motion?\nNominal wind and calibration settings',fontsize=17)
    for i,fam in enumerate(FAMILY):
        rr=[r for r in nominal if r['family']==fam]
        for j,(key,title) in enumerate([('train_local_rms_px','Fitted intervals'),('historical_excluded_rms_px','Historically excluded intervals')]):
            ax=axes[i,j]
            for cam in CAMERA:
                pts=sorted([r for r in rr if r['camera']==cam],key=lambda r:number(r,'range_initial_nm'));xs=[number(r,'range_initial_nm') for r in pts];ys=[number(r,key) if valid(r) else np.nan for r in pts]
                ax.plot(xs,ys,marker=MARKERS[cam],label=CAMERA[cam],lw=1.5,ms=5)
            ax.axhline(baseline[j],color='#222222',ls='--',lw=1,label=f'No-motion baseline: {baseline[j]:.1f} px');xaxis(ax);ax.set_yscale('log');ax.set_ylabel('Patch endpoint RMS (native pixels)');ax.set_title(FAMILY[fam]+' · '+title,fontsize=11)
    axes[0,0].legend(fontsize=8,loc='best');axes[0,1].legend(fontsize=8,loc='best');footer(fig,'Only geometrically admissible fitted configurations are shown; gaps are not interpolated. Historical exclusions are not blind validation.\n'+complete+'; curves are conditional profiles, not range probabilities.');fig.get_layout_engine().set(rect=(0,.055,1,.95));save(fig,out,'RangeMotion')
    fig,axes=plt.subplots(3,2,figsize=(13,11),layout='constrained');fig.suptitle('Does the same motion reproduce the registered cloud path?\nDerived panorama geometry at accepted source patch locations',fontsize=17)
    for i,fam in enumerate(FAMILY):
        for j,(key,title) in enumerate([('geometry_path_rms_px','Full registered path error'),('geometry_bow_px','Maximum signed bow')]):
            ax=axes[i,j]
            for cam in CAMERA:
                pts=sorted([r for r in nominal if r['family']==fam and r['camera']==cam],key=lambda r:number(r,'range_initial_nm'));ax.plot([number(r,'range_initial_nm') for r in pts],[number(r,key) if valid(r) else np.nan for r in pts],marker=MARKERS[cam],label=CAMERA[cam],lw=1.5,ms=5)
            xaxis(ax);ax.set_title(FAMILY[fam]+' · '+title,fontsize=11);ax.set_ylabel('Native source pixels')
            if j==0:ax.set_yscale('log')
            else:ax.axhline(source['signed_max_sag_px'],color='#222222',ls='--',label=f'Source bow: {source["signed_max_sag_px"]:.1f} px');ax.set_yscale('symlog',linthresh=100)
    axes[0,0].legend(fontsize=8);axes[0,1].legend(fontsize=8);footer(fig,'One global chord alignment, no scale fit. Matching the bow alone does not match the whole path.\nThese curves reuse cloud observations and are not independent evidence. '+complete+'.');fig.get_layout_engine().set(rect=(0,.055,1,.95));save(fig,out,'RangeRegisteredPath')
    fig,axes=plt.subplots(3,2,figsize=(13,10),layout='constrained');fig.suptitle('Range sensitivity across all tested nuisance settings',fontsize=17)
    profiles=sorted({r['cell'].split('_r')[0] for r in rows});offset={name:(i-(len(profiles)-1)/2)*.018 for i,name in enumerate(profiles)};camera_colors={'vector':'#1f77b4','bankpitch':'#ff7f0e','smooth6':'#2ca02c'}
    for i,fam in enumerate(FAMILY):
        for j,(key,title) in enumerate([('train_local_rms_px','Fitted local motion'),('geometry_path_rms_px','Full registered path')]):
            ax=axes[i,j]
            for cam in CAMERA:
                rr=[r for r in rows if valid(r) and r['family']==fam and r['camera']==cam];xx=[number(r,'range_initial_nm')*10**offset[r['cell'].split('_r')[0]] for r in rr];yy=[number(r,key) for r in rr];ax.scatter(xx,yy,color=camera_colors[cam],marker=MARKERS[cam],s=32,alpha=.65,label=CAMERA[cam])
            xaxis(ax);ax.set_yscale('log');ax.set_ylabel('RMS error (native pixels)');ax.set_title(FAMILY[fam]+' · '+title,fontsize=11)
    axes[0,0].legend(fontsize=8);fig.text(.03,.012,'Every dot is one completed geometrically admissible configuration; small horizontal offsets separate the five nuisance profiles.\nNo probability distribution or confidence band is represented. '+complete+'.',fontsize=9,color='#4b5563');fig.get_layout_engine().set(rect=(0,.055,1,.95));save(fig,out,'RangeSensitivity')
    good=[r for r in rows if valid(r) and number(r,'train_local_rms_px')>0 and number(r,'geometry_path_rms_px')>0]
    frontier=[];best=np.inf
    for r in sorted(good,key=lambda r:number(r,'train_local_rms_px')):
        if number(r,'geometry_path_rms_px')<best:frontier.append(r);best=number(r,'geometry_path_rms_px')
    fig,ax=plt.subplots(figsize=(11,7),layout='constrained');fig.suptitle('Local motion and registered shape need not prefer the same fit',fontsize=16)
    for fam in FAMILY:
        for cam in CAMERA:
            q=[r for r in good if r['family']==fam and r['camera']==cam];ax.scatter([number(r,'train_local_rms_px') for r in q],[number(r,'geometry_path_rms_px') for r in q],c=COLORS[fam],marker=MARKERS[cam],s=35,alpha=.58,linewidths=.4,edgecolors='white')
    ax.plot([number(r,'train_local_rms_px') for r in frontier],[number(r,'geometry_path_rms_px') for r in frontier],color='#333333',lw=1.2,ls='--',label='Nondominated completed fits')
    for idx,r in enumerate(frontier[::max(1,len(frontier)-1)]):
        label=f'{number(r,"range_initial_nm"):g} NM · '+('smooth roll' if r['camera']=='smooth6' else CAMERA[r['camera']])
        ax.annotate(label,(number(r,'train_local_rms_px'),number(r,'geometry_path_rms_px')),xytext=(18,20 if idx==0 else 6),textcoords='offset points',fontsize=8,bbox={'facecolor':'white','alpha':.85,'edgecolor':'none'},arrowprops={'arrowstyle':'-','color':'#777777'})
    handles=[Line2D([],[],marker='o',ls='',color=COLORS[f],label=FAMILY[f]) for f in FAMILY]+[Line2D([],[],marker=MARKERS[c],ls='',color='#555555',label=CAMERA[c]) for c in CAMERA]
    ax.legend(handles=handles,fontsize=9);ax.set_xscale('log');ax.set_yscale('log');ax.grid(alpha=.2);ax.set_xlabel('Fitted-interval patch endpoint RMS (px; lower is better)');ax.set_ylabel('Full registered path RMS versus source (px; lower is better)');footer(fig,'All completed admissible nuisance settings; dotted line is a numerical trade-off frontier, not a confidence region.\nDifferent assumptions are deliberately mixed here. No probability or independently calibrated noise model is implied. '+complete+'.');fig.get_layout_engine().set(rect=(0,.065,1,.94));save(fig,out,'MotionShapeTradeoff')
    return frontier

def scene_tracks(path):
    d=json.loads(Path(path).read_text());ff=np.arange(len(d['exposure_times_s']));tt=np.asarray(d['exposure_times_s']);kn=np.asarray(d['frames']);C=np.column_stack([np.interp(tt,tt[kn],np.asarray(d['platform_m'])[:,j]) for j in range(3)]);T=np.column_stack([np.interp(tt,tt[np.asarray(d['target_track_frames'])],np.asarray(d['target_track_m'])[:,j]) for j in range(3)])
    # Undo the shared cloud-relative translation for horizontal ground tracks.
    wc=np.asarray(d.get('cloud_wind_mps',[0,0,0]));Cg=C+tt[:,None]*wc;Tg=T+tt[:,None]*wc;R=d.get('earth_radius_m',6371000);earth=np.array([0,0,R+7620]);hC=np.linalg.norm(Cg+earth,axis=1)-R;hT=np.linalg.norm(Tg+earth,axis=1)-R
    return d,tt,Cg,Tg,hC,hT

def trajectories(selected,cells,out,video):
    rows=[]
    for r in selected:
        p=Path(cells)/r['cell']/'Scene.json';rows.append((r,*scene_tracks(p)))
    xy=np.concatenate([v[:,:2]/1000 for _,_,_,C,T,_,_ in rows for v in [C,T]]);lo=xy.min(0);hi=xy.max(0);pad=np.maximum((hi-lo)*.08,1);lo-=pad;hi+=pad
    fig,axes=plt.subplots(2,3,figsize=(14,8),dpi=110);fig.subplots_adjust(left=.06,right=.985,bottom=.17,top=.85,hspace=.36,wspace=.27);fig.suptitle('Three conditional target-path constructions\nSelected by lowest admissible nominal fitted-motion RMS within each family',fontsize=16)
    moving=[]
    for j,(row,d,t,C,T,hC,hT) in enumerate(rows):
        fam=row['family'];color=COLORS[fam];top=axes[0,j];side=axes[1,j];unit=T[0,:2]/np.linalg.norm(T[0,:2]);sC=C[:,:2]@unit/1000;sT=T[:,:2]@unit/1000
        top.plot(C[:,0]/1000,C[:,1]/1000,color='#252525',lw=2,label='Camera aircraft');top.plot(T[:,0]/1000,T[:,1]/1000,color=color,lw=2,label='Target path');top.set_xlim(lo[0],hi[0]);top.set_ylim(lo[1],hi[1]);top.set_aspect('equal',adjustable='box');top.grid(alpha=.2);top.set_xlabel('Initial platform right (km)');top.set_ylabel('Initial platform forward (km)');top.set_title(f'{FAMILY[fam]} · {float(row["range_initial_nm"]):g} NM initially\n{CAMERA[row["camera"]]}',fontsize=10)
        side.plot(sC,hC/1000,color='#252525',lw=2);side.plot(sT,hT/1000,color=color,lw=2);side.axhspan(0,(7620-d['depth_m'])/1000,color='#dbe9ef',alpha=.65,label='Assumed cloud-top layer');side.axhline((7620-d['depth_m'])/1000,color='#6e96a5',lw=1,ls='--');side.set_ylim(0,10);side.set_xlim(min(0,sT.min(),sC.min())-2,max(sT.max(),sC.max())+2);side.grid(alpha=.2);side.set_xlabel('Projection along initial sightline (km)');side.set_ylabel('Geometric altitude (km)')
        cp,=top.plot([],[],'o',color='#222222',ms=7);tp,=top.plot([],[],'o',color=color,ms=7);los,=top.plot([],[],ls='--',color='#555555',lw=1)
        cs,=side.plot([],[],'o',color='#222222',ms=7);ts,=side.plot([],[],'o',color=color,ms=7);ls,=side.plot([],[],ls='--',color='#555555',lw=1)
        moving.append((C,T,hC,hT,sC,sT,cp,tp,los,cs,ts,ls,d.get('earth_radius_m',6371000.)))
    axes[0,0].legend(fontsize=8,loc='best');axes[1,0].legend(fontsize=8,loc='best');label=fig.text(.5,.075,'',ha='center',fontsize=12);fig.text(.04,.015,'Conditional constructions, not identities or range probabilities. Top views share a scale; side views have labeled horizontal scales.\nCloud shading is a schematic altitude band, not reconstructed cloud volume. Full motion-fit and shape residuals remain in the tables.',fontsize=9,color='#4b5563')
    def update(f):
        for C,T,hC,hT,sC,sT,cp,tp,los,cs,ts,ls,R in moving:
            cp.set_data([C[f,0]/1000],[C[f,1]/1000]);tp.set_data([T[f,0]/1000],[T[f,1]/1000]);los.set_data([C[f,0]/1000,T[f,0]/1000],[C[f,1]/1000,T[f,1]/1000]);cs.set_data([sC[f]],[hC[f]/1000]);ts.set_data([sT[f]],[hT[f]/1000]);u=np.linspace(0,1,40);points=C[f]+u[:,None]*(T[f]-C[f]);height=(np.linalg.norm(points+[0,0,R+7620],axis=1)-R)/1000;ls.set_data(sC[f]+u*(sT[f]-sC[f]),height)
        label.set_text(f'Presentation time {f/(30000/1001):.1f} s · camera-to-target dashed lines')
    update(515);fig.savefig(out/'ConditionalTracks.png',dpi=160,facecolor='white');fig.savefig(out/'ConditionalTracks.svg',facecolor='white')
    if video:
        frames=np.unique(np.round(np.linspace(0,1030,345)).astype(int));fps=len(frames)/(1031/(30000/1001));fig.canvas.draw();w,h=fig.canvas.get_width_height();proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-threads','2','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'ConditionalPaths.mp4')],stdin=subprocess.PIPE)
        for f in frames:update(int(f));fig.canvas.draw();proc.stdin.write(np.asarray(fig.canvas.buffer_rgba()).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('FFmpeg failed')
    plt.close(fig)
    return [{'cell':r['cell'],'family':r['family'],'scene_sha256':digest(Path(cells)/r['cell']/'Scene.json'),'selection':'Lowest admissible nominal fitted-motion RMS within family; all completed nominal configurations considered.','train_local_rms_px':number(r,'train_local_rms_px'),'geometry_path_rms_px':number(r,'geometry_path_rms_px')} for r in selected]

def main():
    p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--cells',required=True);p.add_argument('--source-katana',required=True);p.add_argument('--matches',required=True);p.add_argument('--out',default=str(Path(__file__).parent));p.add_argument('--expected',type=int,default=450);p.add_argument('--video',action='store_true');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True);raw=Path(a.results).read_bytes();rows=list(csv.DictReader(io.StringIO(raw.decode())));required=['cell','admissible','range_initial_nm','train_local_rms_px','geometry_path_rms_px']
    for r in rows:
        if any(r.get(k) in [None,''] for k in required):raise ValueError('Incomplete results snapshot; rerun after atomic summary finishes')
    source=json.loads(Path(a.source_katana).read_text());baseline=baselines(a.matches);front=figures(rows,source,baseline,out,a.expected);selected=[]
    for family in FAMILY:
        choices=[r for r in rows if r['stage']=='nominal_full_factorial' and r['family']==family and valid(r)]
        selected.append(min(choices,key=lambda r:number(r,'train_local_rms_px')))
    rep=trajectories(selected,a.cells,out,a.video);manifest={'results_sha256':hashlib.sha256(raw).hexdigest(),'completed_rows':len(rows),'expected_rows':a.expected,'provisional':len(rows)<a.expected,'nominal_rows':sum(r['stage']=='nominal_full_factorial' for r in rows),'no_motion_baseline_train_historical_px':baseline,'representatives':rep,'pareto_cells':[r['cell'] for r in front],'source_katana_sha256':digest(a.source_katana),'matches_sha256':digest(a.matches),'notes':['Plots show numerical conditional profiles; no confidence or probability interpretation.','Rigid registered path uses model projection at accepted source features, not newly rendered-pixel matches.','Motion and shape reuse cloud observations.','No source imagery or identity claim in trajectory video.']};(out/'AssetsManifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
