"""Lossless deduplication of actual TensorSim trace arrays for repository
storage. Keeps every float64 value, groups shared/native arrays by bytes.
Rehydrate original trace JSONL using --restore. No physical calculation.
"""
from pathlib import Path
import argparse,gzip,json,io
import numpy as np
ROOT=Path(__file__).parent

def files(root,pattern):
    return sorted(root.glob(pattern))

def write_gz(p,rows):
    p.write_bytes(gzip.compress((''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows)).encode(),mtime=0))

def compact(root,pattern,keys):
    fns=files(root,pattern)
    arrays={k:[] for k in keys};indices={k:{} for k in keys};records={}
    for p in fns:
        with gzip.open(p,'rt') as f:rows=[json.loads(line) for line in f]
        if rows and keys[0] not in rows[0]:
            raise ValueError(f'{p} is already compacted; restore it first')
        for r in rows:
            for k in keys:
                a=np.asarray(r.pop(k),dtype='<f8')
                key=a.tobytes()
                i=indices[k].get(key)
                if i is None:
                    i=len(arrays[k]);indices[k][key]=i;arrays[k].append(a)
                r[k+'_array_index']=i
        records[p]=rows
    for k,data in arrays.items():
        b=io.BytesIO();np.save(b,np.asarray(data),allow_pickle=False)
        (root/f'raw_arrays_{k}.npy.gz').write_bytes(gzip.compress(b.getvalue(),mtime=0))
    for p,rows in records.items():write_gz(p,rows)
    (root/'trace_array_index.json').write_text(json.dumps(dict(fields=keys,trace_files=[p.name for p in fns],
         store={k:f'raw_arrays_{k}.npy.gz' for k in keys},unique_arrays={k:len(v) for k,v in arrays.items()}),indent=2))
    print(root,len(fns),{k:len(v) for k,v in arrays.items()})

def restore(root,dest):
    manifest=json.loads((root/'trace_array_index.json').read_text())
    arrays={k:np.load(io.BytesIO(gzip.decompress((root/v).read_bytes())),allow_pickle=False) for k,v in manifest['store'].items()}
    dest.mkdir(parents=True,exist_ok=True)
    for name in manifest['trace_files']:
        with gzip.open(root/name,'rt') as f:rs=[json.loads(x) for x in f]
        for r in rs:
            for k,values in arrays.items():r[k]=values[r.pop(k+'_array_index')].tolist()
        write_gz(dest/name,rs)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--restore',type=Path);ap.add_argument('--legacy',action='store_true');a=ap.parse_args()
    root=ROOT/'previous_adapter_control/results' if a.legacy else ROOT/'results'
    if a.restore:restore(root,a.restore)
    else:compact(root,'*_tensor.jsonl.gz' if a.legacy else 'native_trace_*.jsonl.gz',
         ['native_drift_ticks'] if a.legacy else ['unwrapped_drift_ticks','kick_ticks'])
