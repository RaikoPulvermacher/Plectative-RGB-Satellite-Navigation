"""v0.9.2: activate correction without inventing phase->metre or RF law.

Independent simulated calibration runs learn empirical marker-interval
signatures at known calibration speed bands. Native TensorSim phase hashes
index those observations; no physical conversion of phi/omega is used.
Ordinary v0.8 signal generation and v0.9.1 live TensorSim unchanged.
This is a calibrated symbolic-model test, not a real RF measurement.
"""
import argparse,json,gzip,statistics,random,io,hashlib
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from live_tensor import LiveTensor,load_original
from standard_live_trial import PhaseObserver,native_frame
from vehicle_receiver import VehicleReceiver
import vehicle_trial as v08
from stream_fusion import source_term,plus,ORIGIN

ROOT=Path(__file__).parent
OUT=ROOT/'results'
# Independent simulated speed-sensor calibration standards. Two measured
# endpoints per 1000-mm/local-tick band plus two unseen intra-band controls.
# This is a declared calibration granularity, not a phase conversion.
BANDS=[(i,i+999) for i in range(0,16000,1000)]
HORIZON=650
SIDS=[s['id'] for s in v08.SymbolicChannel(0).sources]

def save_rows(p,rows):
    p.write_bytes(gzip.compress((''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows)).encode(),mtime=0))

def save_array(p,a):
    h=io.BytesIO();np.save(h,a,allow_pickle=False);p.write_bytes(gzip.compress(h.getvalue(),mtime=0))

def frame_key(tx,rx):
    # Pure native-state identity; never a supplied global time / step index.
    return (tx['phase_sha256'],rx['phase_sha256'])

def independent_calibration(m):
    # One independently executed standard TensorSim with separate calibration
    # receivers at a range of externally calibrated speeds. No live truth.
    live=LiveTensor(m,'standard',cone=False);prior=native_frame(live)
    labels=[(n,b) for n,(lo,hi) in enumerate(BANDS) for b in (lo,hi)]
    channels=[v08.SymbolicChannel(9000+j,0,True) for j in range(len(labels))]
    decoders=[VehicleReceiver(v08.GOAL) for _ in labels]
    keyed={};blind={b:{s:set() for s in SIDS} for b in range(len(BANDS))}
    raw=np.empty((len(labels),HORIZON,len(SIDS),2),dtype=np.int64)
    phase_rows=[];event_rows=[]
    density_lengths=np.empty((len(labels),HORIZON,len(SIDS)),dtype=np.uint8)
    native_drift=[live.drift.copy()];native_kicks=[live.kicks.copy()]
    (OUT/'calibration_initial_native_nodes.csv.gz').write_bytes(gzip.compress(live.nodes.to_csv(index=False).encode(),mtime=0))
    for tick in range(1,HORIZON+1):
        tx=prior;live.advance();rx=native_frame(live);prior=rx
        key=frame_key(tx,rx)
        assert key not in keyed
        keyed[key]={b:{s:set() for s in SIDS} for b in range(len(BANDS))}
        phase_rows.append(dict(tensor_tx_hash=key[0],tensor_rx_hash=key[1],native_phase_step=rx['step']))
        native_drift.append(live.drift.copy());native_kicks.append(live.kicks.copy())
        for idx,((band,value),chan,decoder) in enumerate(zip(labels,channels,decoders)):
            # Externally calibrated vehicle sensor standards; labels are
            # used only here, never supplied as the live solution.
            received=chan.step(value)
            if idx==0:
                event_rows.append(dict(events={p['source']:[p['event'],p['previous'],p['density']] for p in received}))
            for packet in received:
                sid=packet['source'];i=SIDS.index(sid)
                raw[idx,tick-1,i,:]=(packet['tx_local'],packet['rx_local'])
                density_lengths[idx,tick-1,i]=len(packet['density'])
                d=decoder.satellite(packet)
                if d['tick_difference'] is None or d['missing_previous']:continue
                keyed[key][band][sid].add(d['tick_difference'])
                blind[band][sid].add(d['tick_difference'])
    # Serialize empirical templates, no truth-route labels. Full calibration
    # clock streams plus source and state identities are preserved in raw arrays.
    clock_parts=[]
    for i in range(0,len(labels),8):
        fname=f'calibration_local_clock_pairs_{i:02d}.npy.gz'
        save_array(OUT/fname,raw[i:i+8]);clock_parts.append(fname)
    save_array(OUT/'calibration_density_prefix_lengths.npy.gz',density_lengths)
    drift_parts=[]
    for i in range(0,len(native_drift),160):
        fname=f'calibration_native_drift_{i:04d}.npy.gz'
        save_array(OUT/fname,np.asarray(native_drift[i:i+160]));drift_parts.append(fname)
    # Lossless representation of the original native full phase state:
    # initial raw node phases + unwrapped per-shell drift + cumulative kicks.
    save_array(OUT/'calibration_native_kicks.npy.gz',np.asarray(native_kicks))
    save_rows(OUT/'calibration_native_frames.jsonl.gz',phase_rows)
    save_rows(OUT/'calibration_event_ids.jsonl.gz',event_rows)
    # Live observations may only use one of the recorded native frame keys.
    def serial(t):return {str(b):{s:sorted(v) for s,v in sv.items()} for b,sv in t.items()}
    save_rows(OUT/'phase_keyed_templates.jsonl.gz',
              [dict(tx_hash=k[0],rx_hash=k[1],bands=serial(t)) for k,t in keyed.items()])
    (OUT/'calibration_metadata.json').write_text(json.dumps(dict(bands_mm_per_tick=BANDS,
         calibration_rows=[dict(band=b,sensor_standard_mm=value) for b,value in labels],
         source_order=SIDS,shape=list(raw.shape),clock_pair_parts=clock_parts,columns=['tx_local','rx_local'],samples=HORIZON,
         phase_drift_parts=drift_parts,phase_kicks_file='calibration_native_kicks.npy.gz',
         density_prefix_lengths_file='calibration_density_prefix_lengths.npy.gz',
         shared_event_ids_note='identities/previous pointers common across calibration channels; all exact ordered Fibonacci density prefixes are restored from archived per-channel prefix lengths and the unchanged original FIB sequence',
         blind_templates=serial(blind)),indent=2))
    return keyed,blind

class Corrector:
    def __init__(self,keyed,blind,mode):
        self.keyed=keyed;self.blind=blind;self.mode=mode
    def correct(self,reported,raw,decoded,tx,rx):
        # Only received consecutively linked observations; no timestamps
        # shared across sources, no sender/receiver geometry or true step.
        inputs=[(r['source'],r['rgb'],d['tick_difference']) for r,d in zip(raw,decoded)
                if d['tick_difference'] is not None and not d['missing_previous']]
        if self.mode=='off':return dict(value=reported,state='disabled')
        if len(inputs)<6 or len({rgb for _,rgb,_ in inputs})<3:
            return dict(value=reported,state='insufficient',sources=len(inputs))
        table=self.blind if self.mode=='blind' else self.keyed.get(frame_key(tx,rx))
        if table is None:return dict(value=reported,state='unknown_phase',sources=len(inputs))
        hits=[]
        for band,templates in table.items():
            terms=(0,0,0);count=0
            for sid,rgb,delta in inputs:
                if delta in templates[sid]:
                    terms=plus(terms,source_term(rgb));count+=1
            if count==len(inputs):
                hits.append((band,terms))
        # Do not force a result. Only a connected unique or contiguous set
        # of compatible, empirically labeled calibration bands can constrain.
        if not hits:return dict(value=reported,state='open',sources=len(inputs))
        bands=[b for b,_ in hits]
        if bands!=list(range(bands[0],bands[-1]+1)):
            return dict(value=reported,state='ambiguous',sources=len(inputs),bands=bands)
        lo=BANDS[bands[0]][0];hi=BANDS[bands[-1]][1]
        # Active, conservative correction; no invented sub-band value:
        # only project *reported sensor input* into the supported interval.
        value=max(lo,min(hi,reported))
        return dict(value=value,state='resolved',bands=bands,interval_mm=[lo,hi],
                    sources=len(inputs),terms_BGR=hits[0][1],correction_mm=value-reported)

def errors(rows,k):
    d=[abs(x[k]-x['truth_mm'])/1000 for x in rows]
    return dict(mean_abs_m=statistics.mean(d),max_abs_m=max(d),
                end_signed_m=(rows[-1][k]-rows[-1]['truth_mm'])/1000)

def run_case(m,corrector,name,seed=8,bias=0,noise=0,loss=0,blackout=False,parked=False,
             hidden_start=0,frozen=False,cone=False,fractional=False,clock_skew=True):
    live=LiveTensor(m,'standard',cone=cone)
    assert len(live.nodes)==3133 and len(live.shells)==241
    frame=native_frame(live)
    car=VehicleReceiver(v08.GOAL);baseline=VehicleReceiver(v08.GOAL)
    observer=PhaseObserver();channel=v08.SymbolicChannel(seed+1000,loss,clock_skew)
    sensor=random.Random(seed);truth=hidden_start;original_start=hidden_start;rows=[];raw=[];counts=Counter()
    for tick in range(1,901):
        before=car.state()
        if before['arrived']:break
        cap=(8650 if tick%85<25 else 14550) if fractional else (8000 if tick%85<25 else 14000)
        step=0 if parked or 111<=tick<=130 else min(cap,before['remaining_mm'])
        truth+=step
        reported=max(0,step+round(step*bias)+sensor.randint(-noise,noise)) if step else 0
        tx=frame
        received=channel.step(step,blackout)
        if not frozen:live.advance()
        frame=native_frame(live)
        decoded=[];linked=[]
        for packet in received:
            d=car.satellite(packet);decoded.append(d)
            linked.append(dict(raw=packet,ordinary=d,native=observer.receive(packet,tx,frame)))
        f=corrector.correct(reported,received,decoded,tx,frame)
        corrected=f['value'];counts[f['state']]+=1
        if corrected!=reported:counts['changed']+=1
        if f['state']=='resolved':
            lo,hi=f['interval_mm'];counts['interval_contains_true_step']+=lo<=step<=hi
        # ACTIVE correction is now input to the original additive progress
        # updater. Baseline on same drive receives original sensor unchanged.
        car.vehicle(tick,corrected);baseline.vehicle(tick,reported)
        assert car.origin==ORIGIN
        rows.append(dict(local_tick=tick,truth_mm=truth,simulated_step_mm=step,sensor_mm=reported,
                    corrected_sensor_mm=corrected,estimate_mm=car.progress,baseline_mm=baseline.progress,
                    fix=f,source_relation_BGR=car.state()['source_relation_BGR']))
        raw.append(dict(local_tick=tick,sensor_mm=reported,markers=linked,
              tx_native_hash=tx['phase_sha256'],rx_native_hash=frame['phase_sha256'],fix=f))
        if parked and tick>=450:break
    j=car.finish()
    return dict(mode=corrector.mode,markers=j['journal_events'],ticks=len(rows),arrival=car.state()['arrived'],
           destination_error_m=(truth-v08.GOAL)/1000 if car.state()['arrived'] else None,
           truth_travel_m=(truth-original_start)/1000,fix_counts=dict(counts),
           map_error=errors(rows,'estimate_mm'),paired_sensor_only_error=errors(rows,'baseline_mm'),
           tensor_steps=live.step_count,native=observer.finish(),journal=j),rows,raw

def collision_control():
    # Raw marker streams of two different actual displacements in the very
    # same calibrated band. Independent v0.8 channel replay, equal seeds.
    a=v08.SymbolicChannel(314);b=v08.SymbolicChannel(314)
    n=0
    for _ in range(40):
        x=a.step(8000);y=b.step(8999)
        assert x==y
        n+=len(x)
    return dict(markers=n,identical_full_marker_streams=True,
                distinct_true_steps_mm=[8000,8999],note='Native TensorSim phases also identical for same software schedule. No physical sub-band speed determination from these signals.')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('tensor_file');args=ap.parse_args()
    m=load_original(args.tensor_file);OUT.mkdir(exist_ok=True)
    keyed,blind=independent_calibration(m)
    print('calibration frames',len(keyed),flush=True)
    report=dict(calibration_phase_frames=len(keyed),calibration_bands=BANDS,
       origin=[0,0,0],route_m=v08.GOAL/1000,subband_collision=collision_control(),scenarios={},
       assumptions=['Original v0.8 channel deliberately has symbolic coarse velocity-dependent path cells; retained unchanged.',
        'Independent calibration runs are simulated known velocity standards at band endpoints, not live truth input.',
        'Actual native TensorSim phase frame fingerprints index calibration records; this is a shared repeatable model-state reference, not a physical phase-to-speed conversion or global timestamp passed into receiver.',
        'A phase-agnostic control uses the same pooled calibration without a phase key. Frozen and blackout controls.',
        'Match exact source-local clock interval signatures across at least 6 consecutive-linked sources, all RGB labels. Correct sensor only within empirically compatible bands, preserve reported value otherwise.',
        'Calibration matching does not validate physical signal propagation; TensorSim phases depend on software event order and are not calibrated physical measurements.'])
    plus=dict(bias=.01,noise=70,loss=.05)
    minus=dict(bias=-.01,noise=70,loss=.05)
    mod=dict(bias=.002,noise=70,loss=.05)
    trials=[
       ('ideal','phase',dict()),('moderate','phase',mod),
       ('plus1_off','off',plus),('plus1_phase','phase',plus),
       ('minus1_off','off',minus),('minus1_phase','phase',minus),
       ('minus1_blind','blind',minus),('minus1_frozen','phase',dict(**minus,frozen=True)),
       ('minus1_blackout','phase',dict(**minus,blackout=True)),
       ('fractional_plus','phase',dict(**plus,fractional=True)),
       ('fractional_minus','phase',dict(**minus,fractional=True)),
       ('fractional_minus_off','off',dict(**minus,fractional=True)),
       ('wrong_start','phase',dict(hidden_start=150000)),
       ('stationary','phase',dict(parked=True,loss=.05)),
       ('clock_mismatch','phase',dict(**minus,clock_skew=False)),
       ('cones_enabled','phase',dict(**minus,cone=True))]
    for name,mode,opts in trials:
        c=Corrector(keyed,blind,mode)
        s,rows,raw=run_case(m,c,name,**opts);report['scenarios'][name]=s
        save_rows(OUT/f'{name}_drive.jsonl.gz',rows)
        save_rows(OUT/f'{name}_markers.jsonl.gz',raw)
        print(name,json.dumps({k:v for k,v in s.items() if k not in ('journal','native')}),flush=True)
    (OUT/'Ergebnisse.json').write_text(json.dumps(report,indent=2))
    print('COLLISION',report['subband_collision'])
if __name__=='__main__':main()
