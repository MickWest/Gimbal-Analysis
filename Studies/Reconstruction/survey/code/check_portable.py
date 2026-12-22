"""Neutral-directory smoke check; intentionally tiny fit is not a result."""
import os,sys,json,hashlib
from pathlib import Path
import numpy as np
from survey_api import make_problem,full_graph_path,ROOT
from fit_survey import NOMINAL

def data_hashes():
    return {str(p.relative_to(ROOT/'data')):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'data').rglob('*')) if p.is_file()}

def main():
    assert 'SITREC_ROOT' not in os.environ and 'PYTHONPATH' not in os.environ
    before=data_hashes();out=ROOT/'checks/neutral_api';out.mkdir(parents=True,exist_ok=True)
    cell={'family':'turn','camera':'vector','range_initial_nm':32.,'nuisance':NOMINAL.copy()}
    p=make_problem(cell,holdout='all',output_dir=out);x,fit=p.fit(2);doc=p.save('smoke',x,fit);pred=p.diagnostics(x)[0];path,meta=full_graph_path(p,pred)
    nearcell={**cell,'family':'stop_climb','range_initial_nm':8.}
    near=make_problem(nearcell,holdout='none',output_dir=out/'near');nx,nfit=near.fit(2);near.save('near_smoke',nx,nfit)
    after=data_hashes();assert before==after
    custom=['geometry','joint_validation','near_problem','fit_driver','joint_shape_outer','panorama','airdata','airdata_observations','camera_models','sitrec_scene','hud_pixels','data_paths','camera']
    modules={name:str(Path(sys.modules[name].__file__).resolve().relative_to(ROOT)) for name in custom}
    assert path.shape==(207,2) and np.isfinite(path).all()
    report={'status':'pass','scope':'Portable import/fit/save/derived-path plumbing; two optimizer evaluations are not convergence or scientific validation.','neutral_working_directory':Path.cwd()!=ROOT,'private_environment_variables_unset':True,'data_unchanged':before==after,'input_sha256_before':before,'input_sha256_after':after,'custom_module_locations_relative_to_package':modules,'shape_rows':len(path),'fit_success':fit['success'],'fit_nfev':fit['nfev'],'near_fit_nfev':nfit['nfev'],'near_fit_success':nfit['success']}
    (ROOT/'PortableCheck.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:report[k] for k in ['status','scope','neutral_working_directory','private_environment_variables_unset','data_unchanged','shape_rows']},indent=2))

if __name__=='__main__':main()
