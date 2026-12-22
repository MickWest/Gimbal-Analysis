"""All-data refinement figures, separate from the motion-only survey profiles."""
import argparse,json,os,hashlib
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/gimbal-survey-plot-cache');os.environ.setdefault('XDG_CACHE_HOME','/tmp/gimbal-survey-font-cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from build_assets import COLORS,FAMILY,CAMERA,save

def main():
    p=argparse.ArgumentParser();p.add_argument('--joint',required=True);p.add_argument('--source-katana',required=True);p.add_argument('--out',default=str(Path(__file__).parent));a=p.parse_args();root=Path(a.joint);out=Path(a.out);rows=[json.loads(q.read_text()) for q in sorted((root/'cells').glob('*/Result.json'))];good=[r for r in rows if r['admissible']];source=json.loads(Path(a.source_katana).read_text());src=np.array(source['aligned_center_px']);provisional=len(rows)<18
    if len({r['family'] for r in good})<3:raise ValueError('Need at least one admissible refinement per family')
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,3,figsize=(15,5.2));fig.subplots_adjust(top=.8,bottom=.24,left=.055,right=.985,wspace=.25);fig.suptitle(f'All-data joint refinements: {len(rows)} of 18 completed'+(' — provisional' if provisional else ''),fontsize=17)
    specs=[('all_local_rms_px','Local patch motion','RMS endpoint error (px)'),('geometry_path_rms_px','Full registered path','RMS path error (px)'),('hud_all_bin_fraction','Displayed pointing','All-frame HUD bins satisfied (%)')]
    for ax,(key,title,ylabel) in zip(axes,specs):
        for family in FAMILY:
            rr=sorted([r for r in good if r['family']==family],key=lambda r:r['range_initial_nm']);xx=[r['range_initial_nm'] for r in rr];yy=[r[key]*(100 if key=='hud_all_bin_fraction' else 1) for r in rr];ax.plot(xx,yy,'o-',color=COLORS[family],label=FAMILY[family],lw=1.4,ms=6)
        ax.set_xscale('log');ax.set_xticks([6,8,12,20,32,50]);ax.set_xticklabels(['6','8','12','20','32','50']);ax.grid(alpha=.2);ax.set_xlabel('Initial slant range (NM)');ax.set_ylabel(ylabel);ax.set_title(title,fontsize=13)
        if key=='hud_all_bin_fraction':ax.set_ylim(0,100)
    axes[0].legend(fontsize=9);fig.text(.025,.055,'All cloud matches and derived registered shape enter this refinement: no withheld validation. Each range can use a different selected camera and nuisance setting.\nLines join discrete conditional fits; they are not a fixed-calibration range profile, confidence interval or probability. Seeds and local solver stops remain candidates.',fontsize=10,color='#4b5563');save(fig,out,'JointRefinementSummary')
    best=[min([r for r in good if r['family']==family],key=lambda r:r['exact_joint_objective']) for family in FAMILY]
    fig=plt.figure(figsize=(14,8.5));gs=fig.add_gridspec(2,2,width_ratios=[3.8,1.65],height_ratios=[2.1,1],left=.07,right=.98,bottom=.16,top=.86,hspace=.28,wspace=.17);ax=fig.add_subplot(gs[0,0]);err=fig.add_subplot(gs[1,0]);info=fig.add_subplot(gs[:,1]);info.axis('off');ax.plot(src[:,0],src[:,1],color='black',lw=2.4,label='Source registered path');selected=[]
    for index,row in enumerate(best):
        d=json.loads((root/'cells'/row['cell']/'Scene.json').read_text());k=json.loads((root/'cells'/row['cell']/'Katana.json').read_text());curve=np.array(k['aligned_center_px']);color=COLORS[row['family']];label=FAMILY[row['family']]+f' · {row["range_initial_nm"]:g} NM';ax.plot(curve[:,0],curve[:,1],color=color,lw=1.8,label=label);err.plot(np.arange(len(curve))*5/(30000/1001),curve[:,1]-src[:,1],color=color,lw=1.8)
        record=d['refinement_selection'];cell=record['cell'];n=cell['nuisance'];profile=record['source_cell'].split('_r')[0];text=(FAMILY[row['family']]+'\n'+f'Initial range: {row["range_initial_nm"]:g} NM\n'+CAMERA[row['camera']]+'\n'+f'FOV: {n["fov_deg"]:.3f}° · profile: {profile}\n'+f'Winds: platform {n["platform_wind_knots"]:.0f}, cloud {n["cloud_wind_knots"]:.0f}, target {n["target_wind_knots"]:.0f} kt\n'+f'Path RMS: {row["geometry_path_rms_px"]:.2f} px; local RMS: {row["all_local_rms_px"]:.2f} px')
        info.text(0,.98-index*.32,text,va='top',fontsize=10,color=color,linespacing=1.4)
        selected.append({'cell':row['cell'],'family':row['family'],'source_cell':record['source_cell'],'range_initial_nm':row['range_initial_nm'],'exact_joint_objective':row['exact_joint_objective'],'scene_sha256':hashlib.sha256((root/'cells'/row['cell']/'Scene.json').read_bytes()).hexdigest(),'selection':'Lowest exact joint objective among completed geometrically admissible refinements within this family.'})
    ax.invert_yaxis();ax.grid(alpha=.2);ax.set_ylabel('Chord departure (native pixels, image-down positive)');ax.set_xlabel('Along endpoint chord (native pixels)');ax.legend(fontsize=9,loc='upper center');err.axhline(0,color='#555555',lw=1);err.grid(alpha=.2);err.set_xlabel('Presentation time (s)');err.set_ylabel('Model − source\ncross-track position (px)');fig.suptitle('One selected joint construction per family, compared with the source path',fontsize=17);fig.text(.035,.045,'Selection: minimum exact joint objective within each family. Key nuisance settings are listed at right; full values are stored with each scene.\nOne global chord rotation and translation per path; no scale fit. These are model projections at accepted source patches, not regenerated-image Katanas.\nAll data are fitted. Similar curves establish conditional construction, not range probability, hardware calibration or independent prediction.',fontsize=10,color='#4b5563');save(fig,out,'JointRegisteredPaths')
    (out/'JointFiguresManifest.json').write_text(json.dumps({'completed':len(rows),'expected':18,'provisional':provisional,'selected':selected,'source_katana_sha256':hashlib.sha256(Path(a.source_katana).read_bytes()).hexdigest()},indent=2));print('Joint figures',len(rows),'completed, provisional',provisional)

if __name__=='__main__':main()
