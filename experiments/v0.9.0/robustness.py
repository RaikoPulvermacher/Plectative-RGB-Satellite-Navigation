"""Paired repeat trials with fixed surveyed templates and independent noise.
Compare TensorSim-varying propagation with constant-cost model control.
Only summarized metrics saved; full raw data for the main runs elsewhere.
"""
import json,statistics
from pathlib import Path
import tensor_navigation as t

def run():
    matched=t.PROFILE['profiles']['matched']
    atlas=t.survey(matched);flat_atlas=t.survey(matched,flat=True);scale_atlas=t.survey(matched,flat="scale_matched")
    records=[]
    for seed in range(20,28):
        for label,loss,jitter in [('moderate',.05,2),('stress',.25,8)]:
            for flat,a in [(False,atlas),(True,flat_atlas),('scale_matched',scale_atlas)]:
                s,_,_=t.run_case(label,matched,a,seed=seed,bias=.01,noise=70,loss=loss,jitter=jitter,flat=flat)
                records.append(dict(seed=seed,condition=label,model='scale_matched' if flat=='scale_matched' else 'flat' if flat else 'tensor',
                    destination_error_m=s['actual_destination_error_m'],mean_abs_progress_error_m=s['fusion_error']['mean_abs_m'],
                    fixes=s['fix_counts'],ticks=s['local_ticks'],markers=s['markers']))
        print('completed pair',seed,flush=True)
    groups={}
    for label in ('moderate','stress'):
        groups[label]={}
        for model in ('tensor','flat','scale_matched'):
            rows=[r for r in records if r['condition']==label and r['model']==model]
            arrivals=[abs(r['destination_error_m']) for r in rows if r['destination_error_m'] is not None]
            groups[label][model]=dict(n=len(rows),arrival_count=len(arrivals),
                mean_abs_destination_error_m=statistics.mean(arrivals),max_abs_destination_error_m=max(arrivals),
                mean_progress_error_m=statistics.mean(r['mean_abs_progress_error_m'] for r in rows),
                resolved=sum(r['fixes'].get('resolved',0) for r in rows),
                resolved_containing_truth=sum(r['fixes'].get('band_contains_truth',0) for r in rows),
                ticks=sum(r['ticks'] for r in rows))
    out=Path(__file__).parent/'results'/'Robustness.json'
    out.write_text(json.dumps(dict(records=records,groups=groups),indent=2))
    print(json.dumps(groups,indent=2))
if __name__=='__main__':run()
