"""Generate reproducible shell tables directly from the user-supplied TensorSim.
The original file is not modified or redistributed. Only its outputs are cached.
"""
import argparse,hashlib,importlib.util,sys,json
from pathlib import Path
from dataclasses import asdict
ROOT=Path(__file__).parent

def run(filename):
    p=Path(filename)
    spec=importlib.util.spec_from_file_location('original_tensor_sim',p)
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
    spec.loader.exec_module(m)
    result={'source_name':p.name,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'tensor_version':m.VERSION,'profiles':{}}
    for key,mode,seed in [('matched','linear',42),('mismatch','beta',43)]:
        params=m.Params(max_mpc=120000,shell_mpc=500,occupancy_mode=mode,
            cone_mode='simple',cone_events=200,plots=False,geometry=False,seed=seed)
        nodes,shells,cones,events=m.run_simulation(params)
        # Re-run with xyz enabled to verify that the exact original generates
        # matching tick/interaction outputs without relying on Cartesian geometry.
        from dataclasses import replace
        n2,s2,c2,e2=m.run_simulation(replace(params,geometry=True))
        assert nodes[['x','y','z']].isna().all().all()
        assert nodes.drop(columns=['x','y','z']).equals(n2.drop(columns=['x','y','z']))
        assert shells.equals(s2) and cones.equals(c2) and events.equals(e2)
        result['profiles'][key]=dict(parameters=asdict(params),nodes=len(nodes),
             shell_count=len(shells),geometry_invariant=True,
             events=len(events),event_types=events.action.value_counts().to_dict(),
             shell_rows=shells.to_dict(orient='records'),cone_rows=cones.to_dict(orient='records'),
             event_rows=events.to_dict(orient='records'))
    (ROOT/'tensor_profiles.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    for k,v in result['profiles'].items():print(k,{x:v[x] for x in ('nodes','shell_count','events','event_types','geometry_invariant')})
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('tensor_file');run(ap.parse_args().tensor_file)
