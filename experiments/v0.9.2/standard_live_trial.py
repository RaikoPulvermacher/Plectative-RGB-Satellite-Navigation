"""v0.9.1 MAIN experiment: standard, original TensorSim, actual live phases
and original v0.8 navigation. No new physical relation between phase and
signal time/range: it is a software interface for actual native state data.
"""
import argparse,json,gzip,statistics,random,hashlib
from pathlib import Path
from collections import Counter
import dataclasses
import numpy as np
from live_tensor import LiveTensor,load_original,verify
import vehicle_trial as v08
from vehicle_receiver import VehicleReceiver
from stream_fusion import plus,source_term,ORIGIN

ROOT=Path(__file__).parent
OUT=ROOT/'results'

def archive(path,rows):
    data=''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode()
    path.write_bytes(gzip.compress(data,mtime=0))

def csvz(path,df):
    path.write_bytes(gzip.compress(df.to_csv(index=False).encode(),mtime=0))

def native_frame(engine):
    # All actual native phase observations from the live engine.
    # No assumption that the whole simulation can be measured by a real
    # receiver; this is the explicitly accessible software observation.
    info=engine.snapshot()
    return dict(step=info['tensor_step'],phase_sha256=info['phase_sha256'],
          phi_ticks=engine.nodes.phi_tick.to_numpy(copy=True),
          theta_ticks=engine.nodes.theta_tick.to_numpy(copy=True),
          unwrapped_drift_ticks=engine.drift.copy(),kick_ticks=engine.kicks.copy(),
          turn_ticks=engine.params.turn_ticks,cone_events=info['events'],
          cone_attempts=info['cone_attempts'],cones=info['cones'])

def frame_record(frame):
    # Lossless FACTORIZED raw phase output: original initial node phase,
    # node->shell membership, original unwrapped drift, and original
    # cumulative shell phase kicks reproduce the exact floating output.
    return dict(step=frame['step'],phase_sha256=frame['phase_sha256'],
          unwrapped_drift_ticks=frame['unwrapped_drift_ticks'].tolist(),
          kick_ticks=frame['kick_ticks'].tolist(),cone_events=frame['cone_events'],
          cone_attempts=frame['cone_attempts'],cones=frame['cones'])

class PhaseObserver:
    """Local program receives original ordinary marker plus *native* phases.
    Does not treat data as metres, frequency, signal delay or physical speed.
    Multiple sources carrying the same simulation frame remain distinct
    sources but the same shared phase observation is counted only once."""
    def __init__(self):
        self.pairs={};self.seen_events=set();self.sources={};self.phase_BGR={}
    def receive(self,marker,tx,rx):
        # Actual phase values, not just identifiers, are passed to this
        # observer. Shared frames are matched on identity, not global time.
        ident=(tx['step'],rx['step'],tx['phase_sha256'],rx['phase_sha256'])
        if ident not in self.pairs:
            assert tx['turn_ticks']==rx['turn_ticks']
            assert len(tx['phi_ticks'])==len(rx['phi_ticks'])
            phase_delta=np.mod(rx['phi_ticks']-tx['phi_ticks'],tx['turn_ticks'])
            self.pairs[ident]=dict(changed_phi_nodes=int(np.count_nonzero(tx['phi_ticks']!=rx['phi_ticks'])),
              changed_theta_nodes=int(np.count_nonzero(tx['theta_ticks']!=rx['theta_ticks'])),
              nodes=len(phase_delta),minimum_phase_increment=float(phase_delta.min()),
              maximum_phase_increment=float(phase_delta.max()),
              phase_delta_sha256=hashlib.sha256(phase_delta.astype('<f8').tobytes()).hexdigest(),
              cone_events_between=rx['cone_events']-tx['cone_events'])
        if marker['event'] in self.seen_events:raise ValueError('duplicate marker')
        self.seen_events.add(marker['event']);self.sources[marker['source']]=marker['rgb']
        state=self.pairs[ident]
        key=(tx['step'],rx['step'])
        terms=self.phase_BGR.setdefault(key,{})
        terms[marker['source']]=source_term(marker['rgb'])
        return dict(tx_step=tx['step'],rx_step=rx['step'],tx_phase_sha256=tx['phase_sha256'],
          rx_phase_sha256=rx['phase_sha256'],**state)
    def finish(self):
        return dict(linked_markers=len(self.seen_events),distinct_phase_observations=len(self.pairs),
             distinct_sources=len(self.sources),phase_changed_records=sum(v['changed_phi_nodes']>0 for v in self.pairs.values()),
             theta_changed_records=sum(v['changed_theta_nodes']>0 for v in self.pairs.values()),
             cone_event_observations=sum(v['cone_events_between']>0 for v in self.pairs.values()))

def run(m,name,bias=0,noise=0,loss=0,clock_skew=False,blackout=False,parked=False,cone=False,frozen=False,hidden_start=0):
    live=LiveTensor(m,'standard',cone=cone)
    assert len(live.nodes)==3133 and len(live.shells)==241 and live.params.turn_ticks==129600
    initial=live.nodes.copy();frame=native_frame(live)
    trace=[frame_record(frame)]
    receiver=VehicleReceiver(v08.GOAL);baseline=VehicleReceiver(v08.GOAL)
    observer=PhaseObserver()
    chan=v08.SymbolicChannel(1008,loss,clock_skew);sensor=random.Random(8)
    rows=[];raw=[];truth=hidden_start
    for tick in range(1,901):
        before=receiver.state()
        if before['arrived']:break
        cap=8000 if tick%85<25 else 14000
        step=0 if parked or 111<=tick<=130 else min(cap,before['remaining_mm'])
        truth+=step
        reported=max(0,step+round(step*bias)+sensor.randint(-noise,noise)) if step else 0
        # Standard v0.8 simulator runs unchanged. We link its ordinary clock
        # markers to the actual live state at the surrounding software events.
        # This scheduling relation is NOT a calibration of TensorSim dt to
        # emissions or physical flight time; no delay derived from phase.
        tx_frame=frame
        received=chan.step(step,blackout)
        if not frozen:live.advance()
        frame=native_frame(live)
        if frame['step']!=trace[-1]['step']:trace.append(frame_record(frame))
        receiver.vehicle(tick,reported);baseline.vehicle(tick,reported)
        linked=[]
        for marker in received:
            decoded=receiver.satellite(marker)
            # Original marker clock data are unchanged, plus native phase
            # payload at the sender/receiver *software* event boundaries.
            link=observer.receive(marker,tx_frame,frame)
            linked.append(dict(raw=marker,ordinary_decode=decoded,native=link))
        s=receiver.state()
        assert s['origin']==ORIGIN and s['map_progress_mm']==baseline.progress
        rows.append(dict(local_tick=tick,truth_mm=truth,simulated_step_mm=step,sensor_mm=reported,
            estimate_mm=receiver.progress,source_relation_BGR=s['source_relation_BGR'],marker_count=len(linked)))
        raw.append(dict(local_tick=tick,vehicle_speed_mm_per_tick=reported,markers=linked,
            tx_tensor_step=tx_frame['step'],rx_tensor_step=frame['step']))
        if parked and tick>=450:break
    j=receiver.finish()
    summary=dict(markers=j['journal_events'],ticks=len(rows),arrival=receiver.state()['arrived'],
       destination_error_m=(truth-v08.GOAL)/1000 if receiver.state()['arrived'] else None,
       truth_travel_m=(truth-hidden_start)/1000,mean_abs_error_m=statistics.mean(abs(r['estimate_mm']-r['truth_mm'])/1000 for r in rows),
       tensor_steps=live.step_count,cone_attempts=live.attempts,cone_events=len(live.events),nodes=len(live.nodes),
       shells=len(live.shells),turn_ticks=live.params.turn_ticks,unique_phase_states=len({x['phase_sha256'] for x in trace}),
       physical_signal_feedback_defined=False,native_phase_observer=observer.finish(),journal=j)
    # Verify lossless reconstruction of the actual recorded phase array on
    # EVERY step (not just selected examples). np.mod matches LiveTensor.
    init_phi=initial.phi_tick.to_numpy(dtype=np.float64)
    shells=initial.shell.to_numpy(dtype=int)
    for r in trace:
        drift=np.array(r['unwrapped_drift_ticks'],dtype=np.float64)
        kick=np.array(r['kick_ticks'],dtype=np.float64)
        phase=np.mod(init_phi+drift[shells]+kick[shells],live.params.turn_ticks)
        digest=hashlib.sha256(phase.astype('<f8').tobytes()+kick.astype('<f8').tobytes()).hexdigest()
        assert digest==r['phase_sha256']
    summary['every_native_phase_state_reconstructed_exactly']=True
    return summary,rows,raw,trace,live.events,initial,live.nodes,live.shells

def main():
    ap=argparse.ArgumentParser();ap.add_argument('tensor_file');args=ap.parse_args()
    m=load_original(args.tensor_file);OUT.mkdir(exist_ok=True)
    # Actually run the untouched TensorSim with its original STANDARD
    # parameters and preserve its raw output (no xyz output needed).
    p=dataclasses.replace(m.Params(),geometry=False,plots=False)
    n,s,_,_=m.run_simulation(p)
    assert len(n)==3133 and len(s)==241 and p.turn_ticks==129600
    assert np.array_equal(s.omega_eff.to_numpy(),s.omega_base.to_numpy()*(1+s.alpha.to_numpy()))
    csvz(OUT/'original_standard_nodes.csv.gz',n);csvz(OUT/'original_standard_shells.csv.gz',s)
    # Original cone-enabled batch reference with all other defaults unchanged.
    pc=dataclasses.replace(p,cone_mode='simple')
    nc,sc,cc,ec=m.run_simulation(pc)
    csvz(OUT/'original_cones_nodes.csv.gz',nc);csvz(OUT/'original_cones_shells.csv.gz',sc)
    csvz(OUT/'original_cones.csv.gz',cc);csvz(OUT/'original_cone_events.csv.gz',ec)
    report=dict(original_sha256=hashlib.sha256(Path(args.tensor_file).read_bytes()).hexdigest(),
        standard_params=dataclasses.asdict(p),original_standard_nodes=len(n),original_standard_shells=len(s),
        original_omega_identity_verified=True,original_cone_batch_events=len(ec),
        original_rules=verify(m),scenarios={},
        limitations=['Native state is exposed by software, not a measured local RF observable.',
          'Two systems have independent native clocks; software event order is not a physical dt-to-second conversion.',
          'Original v0.8 signal generation and measured vehicle speed unchanged; no new phase-to-propagation law.',
          'No single node/source spatial assignment is inferred; the shared native frame is recorded and deduplicated.',
          'TensorSim influences phase observations, not the numerical v0.8 map estimate. Physical transmission interface undefined.'])
    mod=dict(bias=.002,noise=70,loss=.05,clock_skew=True)
    plans=[('ideal',{}),('moderate',mod),('blackout',dict(**mod,blackout=True)),
           ('plus1',dict(bias=.01,noise=70,loss=.05,clock_skew=True)),
           ('minus1',dict(bias=-.01,noise=70,loss=.05,clock_skew=True)),
           ('stationary',dict(parked=True,loss=.05)),
           ('wrong_start',dict(hidden_start=150000)),
           ('cones_enabled',dict(**mod,cone=True)),
           ('frozen_control',dict(**mod,frozen=True))]
    for name,args in plans:
        a,rows,raw,trace,events,initial,last,shells=run(m,name,**args)
        report['scenarios'][name]=a
        archive(OUT/f'{name}_drive.jsonl.gz',rows)
        archive(OUT/f'{name}_linked_markers.jsonl.gz',raw)
        # Native timeline data (losslessly factorized). Reuse byte-identical
        # initial/trace objects across trials by their SHA in the index.
        for suffix,df in [('initial_nodes',initial),('last_nodes',last),('last_shells',shells)]:
            data=gzip.compress(df.to_csv(index=False).encode(),mtime=0)
            h=hashlib.sha256(data).hexdigest()[:20];path=OUT/f'raw_{suffix}_{h}.csv.gz'
            if not path.exists():path.write_bytes(data)
            a[suffix+'_file']=path.name
        data=gzip.compress((''.join(json.dumps(x,separators=(',',':'))+'\n' for x in trace)).encode(),mtime=0)
        h=hashlib.sha256(data).hexdigest()[:20];path=OUT/f'native_trace_{h}.jsonl.gz'
        if not path.exists():path.write_bytes(data)
        a['native_trace_file']=path.name
        (OUT/f'{name}_cone_events.json').write_text(json.dumps(events,indent=2))
        print(name,json.dumps({k:v for k,v in a.items() if k not in ('journal',)}),flush=True)
    # Causal distinction: same ordinary RF inputs, different actual native
    # TensorSim fields. No claimed change to signal transit time.
    dynamic=report['scenarios']['moderate'];frozen=report['scenarios']['frozen_control']
    assert dynamic['destination_error_m']==frozen['destination_error_m']==report['scenarios']['blackout']['destination_error_m']
    def ordinary(name):
        with gzip.open(OUT/f'{name}_linked_markers.jsonl.gz','rt') as f:
            return [(r['local_tick'],[m['raw'] for m in r['markers']]) for r in map(json.loads,f)]
    assert ordinary('moderate')==ordinary('frozen_control')==ordinary('cones_enabled')
    assert dynamic['native_phase_observer']['phase_changed_records']>0
    assert frozen['native_phase_observer']['phase_changed_records']==0
    report['matched_controls']=dict(ordinary_markers_identical=True,
          native_dynamic_phase_records=dynamic['native_phase_observer']['phase_changed_records'],
          native_frozen_phase_records=frozen['native_phase_observer']['phase_changed_records'],
          moderate_destination_error_m=dynamic['destination_error_m'],physical_correction_identified=False)
    (OUT/'Ergebnisse.json').write_text(json.dumps(report,indent=2))
    print('MATCHED',report['matched_controls'])
if __name__=='__main__':main()
