"""v0.9.3: direct ordered marker / native TensorSim / prime-bundle fusion.
Concept: Destiny Rai-Ko Pulvermacher; AI-supported implementation; PORL.
No range, clock-to-distance or frequency-to-speed conversion is inserted.
Simulation scheduler and evaluator stay outside the local receiver.
"""
import argparse, dataclasses, hashlib, json, gzip, random, statistics
from pathlib import Path
import numpy as np
from live_tensor import LiveTensor, load_original
from standard_live_trial import native_frame, frame_record, PhaseObserver, archive, csvz
from stream_fusion import source_term, ORIGIN
from vehicle_receiver import VehicleReceiver
import vehicle_trial as v08

ROOT=Path(__file__).parent
OUT=ROOT/'results'

class DirectFusion:
    """Original v0.8 receiver with a lossless joined bundle record.
    Source existence, inner ordered Fibonacci payload, two local clock
    records and native TensorSim phase observations are retained together.
    IDs are identifiers, not measurements of distance or duration.
    """
    def __init__(self):
        self.receiver=VehicleReceiver(v08.GOAL)
        self.observer=PhaseObserver()
        self.journal={}
        self.bundles=[]
        self.receipt_order=[]
    def vehicle(self,local_tick,reported):
        return self.receiver.vehicle(local_tick,reported)
    def satellite(self,marker,tx,rx):
        # Same original marker; two independent local readings at the
        # corresponding software boundaries. No new RF equation.
        ordinary=self.receiver.satellite(marker)
        observation=self.observer.receive(marker,tx,rx)
        ident=marker['event']
        self.journal[ident]=dict(event=ident,source=marker['source'],rgb=marker['rgb'],
             source_existence=1,term_BGR=source_term(marker['rgb']),
             previous=marker['previous'],sender_local_clock=marker['tx_local'],
             receiver_local_clock=marker['rx_local'],
             ordered_fibonacci=marker['density'],clock_relation=ordinary,native=observation)
        self.receipt_order.append(ident)
        self._join_completed()
        return self.journal[ident]
    def _join_completed(self):
        for bundle in self.receiver.core.bundles[len(self.bundles):]:
            # Same prime sizes and original additive outer/inner RGB terms.
            # Only join information by marker ID, retaining original order.
            entries=[self.journal[e] for e in bundle['event_ids']]
            phase_pairs=list(dict.fromkeys((m['native']['tx_step'],m['native']['rx_step'],
                m['native']['tx_phase_sha256'],m['native']['rx_phase_sha256']) for m in entries))
            histories={}
            for m in entries:
                histories.setdefault(m['source'],[]).append(dict(
                    event=m['event'],ordered_fibonacci=m['ordered_fibonacci'],
                    sender_local_clock=m['sender_local_clock'],
                    receiver_local_clock=m['receiver_local_clock'],
                    clock_relation=m['clock_relation'],
                    native_phase_pair_index=phase_pairs.index((m['native']['tx_step'],m['native']['rx_step'],
                    m['native']['tx_phase_sha256'],m['native']['rx_phase_sha256']))))
            self.bundles.append(dict(**bundle,source_histories=histories,
                                     distinct_native_phase_pairs=phase_pairs))
    def state(self):
        # These remain distinct: the existing car-speed/map estimate is
        # not reported as satellite-derived navigation or a correction.
        return dict(**self.receiver.state(),satellite_position_mm=None,
                    satellite_correction_mm=None)
    def finish(self):
        j=self.receiver.finish()
        self._join_completed()
        assert self.receipt_order==[e for b in self.bundles for e in b['event_ids']]
        for b in self.bundles:
            assert sorted(e['event'] for h in b['source_histories'].values() for e in h)==sorted(b['event_ids'])
            for hist in b['source_histories'].values():
                for h in hist:
                    m=self.journal[h['event']]
                    assert h['ordered_fibonacci']==m['ordered_fibonacci']
                    n=m['native']
                    assert tuple(b['distinct_native_phase_pairs'][h['native_phase_pair_index']])==(n['tx_step'],n['rx_step'],n['tx_phase_sha256'],n['rx_phase_sha256'])
        return dict(**j,**self.observer.finish(),ordered_joint_bundles_verified=True,
            origin=list(ORIGIN),satellite_position_mm=None,satellite_correction_mm=None)

def verify_phases(initial,trace,turn):
    init_phi=initial.phi_tick.to_numpy(dtype=np.float64)
    shells=initial.shell.to_numpy(dtype=int)
    for r in trace:
        drift=np.array(r['unwrapped_drift_ticks'],dtype=np.float64)
        kick=np.array(r['kick_ticks'],dtype=np.float64)
        phase=np.mod(init_phi+drift[shells]+kick[shells],turn)
        digest=hashlib.sha256(phase.astype('<f8').tobytes()+kick.astype('<f8').tobytes()).hexdigest()
        assert digest==r['phase_sha256']

def store_trace(trace,initial,live):
    # Save lossless raw phase inputs generated in this run. Deduplicate
    # identical traces; all original shell rows and initial node rows stay raw.
    verify_phases(initial,trace,live.params.turn_ticks)
    data=gzip.compress((''.join(json.dumps(x,separators=(',',':'))+'\n' for x in trace)).encode(),mtime=0)
    h=hashlib.sha256(data).hexdigest()[:20]
    path=OUT/f'native_trace_{h}.jsonl.gz'
    if not path.exists():path.write_bytes(data)
    paths={'native_trace':path.name}
    for key,df in (('initial_nodes',initial),('last_nodes',live.nodes),('last_shells',live.shells)):
        data=gzip.compress(df.to_csv(index=False).encode(),mtime=0)
        h=hashlib.sha256(data).hexdigest()[:20]
        p=OUT/f'{key}_{h}.csv.gz'
        if not p.exists():p.write_bytes(data)
        paths[key]=p.name
    return paths

def run_case(m,name,*,bias=0,noise=0,loss=0,clock_skew=False,cone=False,
             collision_step=None,parked=False):
    live=LiveTensor(m,'standard',cone=cone)
    assert len(live.nodes)==3133 and len(live.shells)==241 and live.params.turn_ticks==129600
    initial=live.nodes.copy()
    frame=native_frame(live);trace=[frame_record(frame)]
    receiver=DirectFusion()
    chan=v08.SymbolicChannel(1008,loss,clock_skew);sensor=random.Random(8)
    inputs=[];evaluation=[];truth=0
    ticks=40 if collision_step is not None else (40 if parked else 900)
    for tick in range(1,ticks+1):
        before=receiver.state()
        if before['arrived']:break
        cap=8000 if tick%85<25 else 14000
        # Same v0.8 road policy. The collision inputs vary only externally.
        step=collision_step if collision_step is not None else (0 if parked or 111<=tick<=130 else min(cap,before['remaining_mm']))
        truth+=step
        reported=8500 if collision_step is not None else (max(0,step+round(step*bias)+sensor.randint(-noise,noise)) if step else 0)
        tx_frame=frame
        received=chan.step(step)
        live.advance();frame=native_frame(live);trace.append(frame_record(frame))
        receiver.vehicle(tick,reported)
        linked=[receiver.satellite(marker,tx_frame,frame) for marker in received]
        state=receiver.state()
        assert state['origin']==ORIGIN
        inputs.append(dict(local_tick=tick,reported_vehicle_speed_mm_per_tick=reported,markers=linked))
        evaluation.append(dict(local_tick=tick,truth_mm=truth,simulated_step_mm=step,
             map_progress_vehicle_sensor_mm=state['map_progress_mm'],
             satellite_correction_mm=state['satellite_correction_mm'],
             map_remaining_mm=state['remaining_mm'],arrival_reported=state['arrived']))
    j=receiver.finish()
    archive(OUT/f'{name}_inputs.jsonl.gz',inputs)
    archive(OUT/f'{name}_prime_bundles.jsonl.gz',receiver.bundles)
    archive(OUT/f'{name}_external_evaluation.jsonl.gz',evaluation)
    paths=store_trace(trace,initial,live)
    (OUT/f'{name}_cone_events.json').write_text(json.dumps(live.events,indent=2))
    final=evaluation[-1]
    result=dict(**j,ticks=len(inputs),tensor_steps=live.step_count,
          native_shells=len(live.shells),native_nodes=len(live.nodes),turn_ticks=live.params.turn_ticks,
          cone_attempts=live.attempts,cone_events=len(live.events),
          true_travel_mm=truth,map_progress_vehicle_sensor_mm=final['map_progress_vehicle_sensor_mm'],
          map_sensor_signed_error_mm=final['map_progress_vehicle_sensor_mm']-truth,
          map_arrival_reported=final['arrival_reported'],
          actual_destination_error_mm=truth-v08.GOAL if final['arrival_reported'] else None,
          phase_reconstruction_verified=True,raw_files=paths)
    print(name,json.dumps({k:v for k,v in result.items() if k!='raw_files'}),flush=True)
    return result,inputs,receiver.bundles,evaluation

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('tensor_file')
    a=parser.parse_args();m=load_original(a.tensor_file)
    OUT.mkdir(exist_ok=True)
    # First execute the unmodified original function in standard configuration.
    # Only output geometry/plot options disabled, as in v0.9.1.
    p=dataclasses.replace(m.Params(),geometry=False,plots=False)
    n,s,_,_=m.run_simulation(p)
    assert len(n)==3133 and len(s)==241
    assert np.array_equal(s.omega_eff.to_numpy(),s.omega_base.to_numpy()*(1+s.alpha.to_numpy()))
    csvz(OUT/'original_standard_nodes.csv.gz',n);csvz(OUT/'original_standard_shells.csv.gz',s)
    report=dict(original_sha256=hashlib.sha256(Path(a.tensor_file).read_bytes()).hexdigest(),
        route_m=v08.GOAL/1000,original_omega_identity_verified=True,standard_params=dataclasses.asdict(p),
        scenarios={},new_conversion_to_metric=False,global_clock_required=False,
        caveats=['Live adapter is unchanged from v0.9.1; software scheduling pairs phase states with markers, not physical signal transit.',
           'v0.8 channel remains synthetic with integer path-cell movement and assumed Fibonacci traversal budgets.',
           'Source phases are common software observations, not independent RF measurements.',
           'No operation for a satellite-derived metric position supplied by these interfaces; null is not a zero-error result.',
           'Gap flags preserve v0.8 clock comparison against last received marker, not a reconstruction of missed markers.'])
    for name,args in [('ideal',{}),('moderate',dict(bias=.002,noise=70,loss=.05,clock_skew=True)),
                      ('plus1_cones',dict(bias=.01,noise=70,loss=.05,clock_skew=True,cone=True)),
                      ('parked',dict(parked=True))]:
        report['scenarios'][name]=run_case(m,name,**args)[0]
    a,ia,ba,ea=run_case(m,'collision_A',collision_step=8000)
    b,ib,bb,eb=run_case(m,'collision_B',collision_step=8999)
    assert ia==ib and ba==bb
    assert a['true_travel_mm']!=b['true_travel_mm']
    assert a['map_progress_vehicle_sensor_mm']==b['map_progress_vehicle_sensor_mm']
    report['scenarios']['collision_A']=a;report['scenarios']['collision_B']=b
    report['same_input_control']=dict(identical_full_received_inputs=True,identical_joint_bundles=True,
        marker_count_each=a['journal_events'],different_hidden_displacements_mm=[a['true_travel_mm'],b['true_travel_mm']],
        same_reported_progress_mm=a['map_progress_vehicle_sensor_mm'],
        signed_vehicle_sensor_errors_mm=[a['map_sensor_signed_error_mm'],b['map_sensor_signed_error_mm']],
        scope='Ambiguity in the existing synthetic v0.8 signal generation, not a test of physical GPS or TdR.')
    (OUT/'Ergebnisse.json').write_text(json.dumps(report,indent=2))
    print('CONTROL',report['same_input_control'],flush=True)
if __name__=='__main__':main()
