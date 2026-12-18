"""v0.9.1: original TensorSim is advanced LIVE alongside the receiver.
Normal v0.8 markers remain ordinary clock records and native TensorSim phase
data is separately recorded. A second, functional coupling experiment
reuses (does not invent) the v0.9.0 hypothetical signal adapter, now fed live
TensorSim state. The original model does not specify RF propagation.
"""
import argparse,json,statistics,random,gzip
from pathlib import Path
from collections import Counter
import numpy as np
from live_tensor import LiveTensor,load_original,verify
import tensor_navigation as old
import vehicle_trial as v08
from vehicle_receiver import VehicleReceiver

ROOT=Path(__file__).parent

class LivePath:
    """Vectorized equivalent of the EXISTING v0.9.0 cost adapter.
    Numeric equality to the archived adapter is verified. No new law.
    """
    def __init__(self,live):
        self.live=live
        self.shell_index=np.array([[(k+i*17)%len(live.shells) for k in range(old.MAXPATH)] for i in range(old.N)])
        stage=np.searchsorted(old.ENDS,np.arange(old.MAXPATH),side='right')
        self.fibcost=np.array(old.FIB)[stage]//16
        self.refresh()
    def refresh(self):
        f=self.live.shells
        costs=(2+np.rint(6*f.fill.to_numpy()).astype(int)
           +np.rint(8*f.alpha.to_numpy()).astype(int)
           +np.rint(10*f.omega_eff.to_numpy()).astype(int)
           +np.rint(3*f.trichter_depth.to_numpy()).astype(int)
           +f.drift_ticks.to_numpy().astype(int)//16000
           +np.rint(np.abs(f.delta_phi_tick.to_numpy())/512).astype(int))
        cell=np.maximum(1,costs[self.shell_index]+self.fibcost)
        self.prefix=np.concatenate((np.zeros((old.N,1),dtype=np.int64),np.cumsum(cell,axis=1)),axis=1).tolist()
    # Delegate path geometry and stage tags EXACTLY to v0.9.0.
    path=old.TensorPath.path
    local=old.TensorPath.local

class LiveChannel(old.Channel):
    def __init__(self,m,profile,seed,loss=0,jitter=0,blackout=False,freeze=False):
        # Original v0.9.0 broadcast and local-clock behavior unchanged.
        super().__init__(old.PROFILE['profiles'][profile],seed,loss,jitter,blackout=blackout)
        self.live=LiveTensor(m,profile,cone=True)
        self.paths=LivePath(self.live)
        self.freeze=freeze
        self.native=self.live.snapshot()
    def emit(self,map_mm):
        if self.epoch>=0 and not self.freeze:
            self.native=self.live.advance()
            self.paths.refresh()
        return super().emit(map_mm)

def verify_adapter(m):
    live=LiveTensor(m,'matched')
    adapter=LivePath(live)
    for _ in range(10):
        expected=old.TensorPath(live.profile()).prefix
        assert adapter.prefix==expected
        live.advance();adapter.refresh()
    return True

def run_native(m,name,bias=0,noise=0,loss=0,clock_skew=False,blackout=False,parked=False):
    """Normal v0.8 signal physics unchanged; native TensorSim recorded
    at each software event group. No signal-delay law has been added.
    """
    car=VehicleReceiver(old.GOAL)
    live=LiveTensor(m,'matched')
    ch=v08.SymbolicChannel(1008,loss,clock_skew);rng=random.Random(8)
    rows=[];raw=[];trace=[];truth=0
    for tick in range(1,901):
        before=car.state()
        if before['arrived']:break
        cap=8000 if tick%85<25 else 14000
        step=0 if parked or 111<=tick<=130 else min(cap,before['remaining_mm'])
        truth+=step
        reported=max(0,step+round(step*bias)+rng.randint(-noise,noise)) if step else 0
        # Software scheduling: simultaneous advancement of each independent
        # state, NOT calibration of the TensorSim dt to a physical second.
        native=live.advance();trace.append(native)
        car.vehicle(tick,reported)
        markers=ch.step(step,blackout)
        for marker in markers:car.satellite(marker)
        state=car.state();assert state['origin']==(0,0,0)
        rows.append(dict(local_tick=tick,truth_mm=truth,estimate_mm=car.progress,source_relation_BGR=state['source_relation_BGR']))
        raw.append(dict(local_tick=tick,vehicle_speed_mm_per_tick=reported,markers=markers,
                        tensor_step=native['tensor_step'],tensor_phase_sha256=native['phase_sha256']))
        if parked and tick>=450:break
    j=car.finish();s=dict(markers=j['journal_events'],ticks=len(rows),arrival=car.state()['arrived'],
         destination_error_m=(truth-old.GOAL)/1000 if car.state()['arrived'] else None,truth_travel_m=truth/1000,
         tensor_steps=live.step_count,cone_attempts=live.attempts,cone_events=len(live.events),
         unique_phase_states=len({x['phase_sha256'] for x in trace}),
         mode='ordinary v0.8 markers; native TensorSim states recorded without a delay mapping',
         mean_abs_error_m=statistics.mean(abs(r['estimate_mm']-r['truth_mm'])/1000 for r in rows),journal=j)
    return s,rows,raw,trace,live.events

def run_coupled(m,name,bias=.01,noise=70,loss=.05,jitter=2,freeze=False,aid=True,parked=False,blackout=False):
    """Functional coupling using the PREVIOUS, hypothetical v0.9.0 adapter.
    The fixed atlas is calibrated at the initial TensorSim state using a
    separate independent survey; it is deliberately not updated using the
    hidden true position. Dynamic calibration is not supplied as an oracle.
    """
    ch=LiveChannel(m,'matched',seed=1008,loss=loss,jitter=jitter,blackout=blackout,freeze=freeze)
    car=VehicleReceiver(old.GOAL);baseline=VehicleReceiver(old.GOAL)
    # Independent survey of the same initial shell profile, using the existing
    # reference station and calibration procedure. No new position law.
    atlas=old.survey(ch.live.profile())
    f=old.Fusion(atlas);rng=random.Random(8)
    truth=0;rows=[];raw=[];trace=[];counts=Counter()
    m0,r0=ch.emit(0)
    for x in m0:car.satellite(x)
    if aid:f.tracker.receive(m0,r0)
    raw.append(dict(local_tick=0,mobile=m0,reference=r0 if aid else [],sensor_mm=0,tensor_step=0))
    trace.append(ch.native)
    for tick in range(1,901):
        before=car.state()
        if before['arrived']:break
        cap=8000 if tick%85<25 else 14000
        step=0 if parked or 111<=tick<=130 else min(cap,before['remaining_mm'])
        truth+=step
        measured=max(0,step+round(step*bias)+rng.randint(-noise,noise)) if step else 0
        car.vehicle(tick,measured);baseline.vehicle(tick,measured)
        ms,rs=ch.emit(truth);trace.append(ch.native)
        for x in ms:car.satellite(x)
        pred=car.progress
        fix=f.observe(ms,rs,pred) if aid else dict(state='disabled',estimate_mm=pred,pairs=0)
        counts[fix['state']]+=1
        if fix['state']=='resolved':
            counts['changed']+=fix['estimate_mm']!=pred
            lo,hi=fix['band_mm'];counts['band_contains_truth']+=lo<=truth<=hi
        car.progress=fix['estimate_mm']
        assert car.origin==(0,0,0)
        rows.append(dict(local_tick=tick,truth_mm=truth,estimate_mm=car.progress,speed_only_mm=baseline.progress,
                         fix=fix,source_relation_BGR=car.state()['source_relation_BGR']))
        raw.append(dict(local_tick=tick,mobile=ms,reference=rs if aid else [],sensor_mm=measured,
                   tensor_step=ch.native['tensor_step'],tensor_phase_sha256=ch.native['phase_sha256']))
        if parked and tick>=450:break
    j=car.finish()
    return dict(markers=j['journal_events'],ticks=len(rows),arrival=car.state()['arrived'],
       destination_error_m=(truth-old.GOAL)/1000 if car.state()['arrived'] else None,truth_travel_m=truth/1000,
       tensor_steps=ch.live.step_count,cone_attempts=ch.live.attempts,cone_events=len(ch.live.events),
       unique_phase_states=len({x['phase_sha256'] for x in trace}),fix_counts=dict(counts),
       mean_abs_error_m=old.errors(rows,'estimate_mm')['mean_abs_m'],paired_speed_error_m=old.errors(rows,'speed_only_mm')['mean_abs_m'],
       mode='previous hypothetical v0.9.0 adapter, '+('frozen control' if freeze else 'actual evolving TensorSim'),
       journal=j),rows,raw,trace,ch.live.events

def causal_check(m):
    # Same exact driving input, raw channel seeds, private clocks, map and
    # packet schedule. Only live TensorSim stepping vs freeze differs.
    live=LiveChannel(m,'matched',1008);frozen=LiveChannel(m,'matched',1008,freeze=True)
    loc=0;changed=0;identical=0;changed_after_cone_kick=0
    for t in range(251):
        loc+=0 if t==0 else 8000
        a,ar=live.emit(loc);b,br=frozen.emit(loc)
        for x,y in zip(sorted(a,key=lambda z:z['event']),sorted(b,key=lambda z:z['event'])):
            assert x['event']==y['event'] and x['tx_local']==y['tx_local']
            d=x['rx_local']!=y['rx_local']
            changed+=d;identical+=not d
            changed_after_cone_kick+=bool(d and live.native['max_absolute_kick']>0)
    assert changed>0 and live.live.step_count==250 and frozen.live.step_count==0
    return dict(compare_markers=changed+identical,changed_rx_local=changed,unchanged_rx_local=identical,
         changed_with_nonzero_cone_phase_kick=changed_after_cone_kick,
         live_tensor_steps=live.live.step_count,frozen_tensor_steps=frozen.live.step_count,
         caveat='Causality in existing hypothetical v0.9 adapter, not empirical RF physics; nonzero cone kick co-occurrence is not isolated cone causality.')

def save(path,items):
    path.write_bytes(gzip.compress((''.join(json.dumps(x,separators=(',',':'))+'\n' for x in items)).encode(),mtime=0))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('tensor_file');args=ap.parse_args()
    m=load_original(args.tensor_file)
    out=ROOT/'results';out.mkdir(exist_ok=True)
    report=dict(original_sha256=old.PROFILE['source_sha256'],original_rule_checks=verify(m),
        exact_v09_adapter_equivalence=verify_adapter(m),causal_check=causal_check(m),scenarios={})
    plans=[
       ('native_ideal',run_native,{}),
       ('native_moderate',run_native,dict(bias=.002,noise=70,loss=.05,clock_skew=True)),
       ('native_blackout',run_native,dict(bias=.002,noise=70,loss=.05,clock_skew=True,blackout=True)),
       ('native_halt',run_native,dict(parked=True,loss=.05)),
       ('v09_frozen',run_coupled,dict(freeze=True)),
       ('v09_live',run_coupled,{}),
       ('v09_live_no_reference',run_coupled,dict(aid=False)),
       ('v09_live_blackout',run_coupled,dict(blackout=True)),
       ('v09_live_halt',run_coupled,dict(parked=True))]
    for name,run,opts in plans:
        s,rows,raw,trace,events=run(m,name,**opts);report['scenarios'][name]=s
        save(out/f'{name}_drive.jsonl.gz',rows)
        save(out/f'{name}_markers.jsonl.gz',raw)
        # Native drift array and phase fingerprint every step, preserved exact
        # source events separate from reception. Events and trace reconstructable.
        save(out/f'{name}_tensor.jsonl.gz',trace)
        (out/f'{name}_cone_events.json').write_text(json.dumps(events,indent=2))
        print(name,json.dumps({k:v for k,v in s.items() if k!='journal'}),flush=True)
    assert report['scenarios']['native_moderate']['destination_error_m']==report['scenarios']['native_blackout']['destination_error_m']
    (out/'Ergebnisse.json').write_text(json.dumps(report,indent=2))
    print('CAUSAL',report['causal_check'])
if __name__=='__main__':main()
