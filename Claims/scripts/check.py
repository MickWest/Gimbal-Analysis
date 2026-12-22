"""Read local study tables. No network or external program required."""
import csv,json,math as m
from pathlib import Path
from statistics import median as med,mean
def rows(name):
    with open('data/'+name+'.csv',encoding='utf-8-sig') as f: return list(csv.DictReader(f))
def f(row,key): return float(row[key])
def col(rs,k): return [f(r,k) for r in rs]
def span(rs,k): return max(col(rs,k))-min(col(rs,k))
def middle(rs,k): return med(col(rs,k))
def dump(d):
    return json.loads(json.dumps(d),parse_float=lambda x: round(float(x),6))
axis=rows('axis')
hud=rows('display')
assert len(axis)==len(hud)==1031
def delta(i,j,k='angle_deg'):
    return middle(axis[j-1:j+29],k)-middle(axis[i-1:i+29],k)
angles=[delta(1,571,k) for k in axis[0] if k.startswith('angle_deg')]
events=[]
for lo,hi in [(690,731),(785,835),(835,950),(950,1001)]:
    a,b=[middle(axis[t-1:t+20],'angle_deg') for t in (lo,hi)]
    def progress(n):return (f(axis[n-1],'median5_deg')-a)/(b-a)
    at=[next(n for n in range(lo+20,hi+1) if progress(n)>=u) for u in (.1,.5,.9)]
    events.append(dict(before=a,after=b,change=b-a,crossings=at,seconds_10_90=(at[2]-at[0])*1001/30000))
    if lo==835:
        marks={str(n):progress(n) for n in [771,891,931,941]}
assert [e['crossings'][1] for e in events]==[722,818,891,983]
model=rows('model')
timing={}
for k in ('air','ground'):
    key=k+'_kt'
    r=min((r for r in model if r['mean_'+key]),key=lambda r:f(r,'mean_'+key))
    block=[x for x in model if x['start'] and f(r,'mean_start')<=f(x,'start')<f(r,'mean_end')]
    assert len(block)==10 and abs(mean(col(block,key))-f(r,'mean_'+key))<.000002
    valid=[x for x in model if x[key]]
    v=min(valid,key=lambda x:f(x,key))
    timing[k]=dict(label=r['label'],window=[block[0]['start'],block[-1]['end']],center=mean(col(block,'midpoint')),
        mean_kt=mean(col(block,key)),min_kt=f(v,key),interval=[v['start'],v['end']],
        min_in_band_kt=min(f(x,key) for x in valid if 861<=f(x,'midpoint')<=920),
        along_zero_bracket=[y['start'] for x,y in zip(valid,valid[1:]) if f(x,k+'_along_kt')*f(y,k+'_along_kt')<0])
h=rows('figure6-height')
track=rows('figure6-tracks')[1:] # first published object position absent
def xy(r,p):return complex(f(r,p+'_x_nm'),f(r,p+'_y_nm'))
obs=[xy(r,'jet') for r in track]
obj=[xy(r,'object') for r in track]
ray=[(x-o)/abs(x-o) for x,o in zip(obj,obs)]
d0,d1=[f(r,'horizontal_nm') for r in (h[1],h[-1])]
curved=[o+u*(d0+(d1-d0)*i/(len(ray)-1)) for i,(o,u) in enumerate(zip(obs,ray))]
assert max(abs(curved[i]-obj[i]) for i in (0,-1))<1e-6
def low(v):return min(abs(y-x)*10800 for x,y in zip(v,v[1:]))
def height_change(deg):
    return 6076.12*(f(h[-1],'horizontal_nm')*m.tan(m.radians(-2+deg))-f(h[0],'horizontal_nm')*m.tan(m.radians(-2)))
paired=rows('pairs')
def better(r):return all(f(r,'turn_'+k)<f(r,'reversal_'+k) for k in ('all_local_rms_px','geometry_path_rms_px'))
cloud=rows('figure9')
pano={}
for law in ['additive','projected']:
    q=[r for r in rows('orientation_paths') if r['method']==law]
    flow=[r for r in rows('leveled-motion') if r['method']==law]
    y=col(q,'y_px')
    deg=.35/428
    def stabilized(start):
        return med(f(a,'angle_deg')-f(b,'turn_ccw_deg') for a,b in zip(axis[start:start+30],flow[start:start+30]))
    pano[law]=dict(net_down_deg=y[-1]*deg,max_down_deg=max(y)*deg,max_frame=y.index(max(y))*5,
        recovery_deg=(max(y)-y[-1])*deg,last_100_up_deg=(y[-21]-y[-1])*deg,
        motion_deg=[middle(flow[i:i+30],'motion_deg') for i in [0,570]],
        streak_deg=[middle(flow[i:i+30],'streak_deg') for i in [0,570]],
        stabilized_axis_change_deg=stabilized(570)-stabilized(0),
        hypothetical_gain_ft=height_change(-y[-1]*deg))
assert len(rows('matches'))==8179
speed=[]
for t in (560,722,818,891,983):
    part=flow[t-11:t+10]
    speed.append([t,med(m.hypot(f(r,'dx_px'),f(r,'dy_px'))/(f(r,'end')-f(r,'start')) for r in part)])
blob=rows('gimbal_blob')
sizes={}
for mode in ('white-hot','black-hot'):
    a=[r for r in blob if r['polarity']==mode and r['failed']=='False']
    sizes[mode]={'frame_windows':[[w[0]['frame'],w[-1]['frame']] for w in (a[:30],a[-30:])]}
    for k in ('L50_area_px','L50_major_px','L10_area_px','L10_major_px','clipped_fraction'):
        sizes[mode][k]=[middle(w,k) for w in (a[:30],a[-30:])]
def difference(r,h,v,z):
    return m.degrees(m.atan2(h+34.4*z,r+34.4*v)-m.atan2(h,r))
out=dict(Axis=dict(early_deg=angles,white_only=delta(1,341),black_only=delta(381,571),late=events,third_fractions=marks),
 Track=dict(timing=timing,n_rays=len(ray),ground_min_original_kt=low(obj),ground_min_linear_depth_kt=low(curved),
    height_gain_ft=f(h[-1],'model_gain_ft'),minimum_model_alt_ft=25000+6076.12*min(col(track,'object_z_nm')),
    end_alt_ft=25000+6076.12*f(track[-1],'object_z_nm'),model_elevation_change_deg=f(h[-1],'model_elevation_deg')-f(h[0],'model_elevation_deg'),
    flat_elevation_change_deg=f(h[-1],'constant_height_elevation_deg')-f(h[0],'constant_height_elevation_deg')),
 Pan=dict(paths=pano,streak_drop_deg=f(rows('streaks')[-1],'streak_drop'),first600_bank=[f(hud[i],'bank_deg') for i in [0,599]],
    extreme_bank=min(col(hud[:600],'bank_deg')),flow_px_frame=speed,observed_rise_px=f(cloud[-1],'observed_up'),
    fixed_rise_px=f(cloud[-1],'fixed_near_up'),max_near_far_difference_px=max(abs(f(r,'fixed_near_up')-f(r,'fixed_far_up')) for r in cloud),
    paired_lower=sum(map(better,paired)),both_converged=sum(r['both_success']=='True' for r in paired),pairs=len(paired)),
 Geometry=dict(elevation_changes_deg=[difference(*x) for x in [(60000,-2000,100,0),(60000,-2000,100,-17),(60000,-2000,-300,0),(15000,-500,-60,0),(15000,0,-60,0),(15000,-500,-60,5)]],
    closure_fraction=1-m.tan(m.radians(2))/m.tan(m.radians(2.4))),
 Size=dict(polarity=sizes,range_drop_pct=dict(linear=100*(1-1/1.15),area=100*(1-1/m.sqrt(1.15)),printed=100*(1-6.8/8)),
    gaussian_area_growth_pct=100*(m.log(2.22)/m.log(2)-1),ten_meter_span_px={str(r):m.degrees(2*m.atan(5/(r*1852)))*428/.35 for r in [6,8,30]}),
 Pod=dict(seven_fields_deg=7*.35,mean_deg_s=7*.35/.3),
 Optics=dict(shared_input_deg=[10,30],common_correction_deg=-10,output_deg=[t-10 for t in [10,30]],upstream_second_turn_deg=5,second_output_pair_deg=[10-10,30+5-10]))
Path('out').mkdir(exist_ok=True)
Path('out/checks.json').write_text(json.dumps(dump(out),indent=2)+'\n')
