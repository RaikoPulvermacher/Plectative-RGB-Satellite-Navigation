#!/usr/bin/env python3
"""No conventional light speed, geometric ranging, Doppler equation,
Newton, ART/SRT or global-time model in this symbolic signal experiment.
The external generator supplies independent simulated local vehicle speeds,
an abstract additive density-path model and hidden route truth.
The map's previously determined length is a metric external input.
"""
from pathlib import Path
import json,gzip,random,statistics
from vehicle_receiver import VehicleReceiver
from stream_fusion import FIB, token

ROOT=Path(__file__).parent
ROAD=json.loads((ROOT/'route.json').read_text())
GOAL=round(ROAD['distance_meters']*1000)
CADENCE=1_000_000 # arbitrary simulation ticks, NOT seconds or physical RF
SOURCES=12
# Model choice (not TdR physical law): successive path stages have additive
# Fibonacci budgets. Delay in arbitrary ticks, not distance in metres.
WIDTHS=[500,500]
while len(WIDTHS)<len(FIB):WIDTHS.append(WIDTHS[-1]+WIDTHS[-2])

def traversal(budget):
    """Traverse ordered stages; elapsed delay is sum of complete stages and tail."""
    used=0;tags=[]
    for f,width in zip(FIB,WIDTHS):
        tags.append(f)
        if budget<used+width:
            tail=budget-used
            return tuple(tags),used+tail
        used+=width
    raise ValueError('synthetic path outside configured stages')

class SymbolicChannel:
    """Source clocks have private origins. No real orbit geometry.
    Source and vehicle flows alter the abstract propagation budget.
    Interval compression/stretching emerges from arrival scheduling,
    not a Doppler shift supplied by a formula or a labelled result.
    """
    def __init__(self,seed,loss=0,clock_skew=False):
        self.r=random.Random(seed)
        self.loss=loss;self.rx_origin=2_000_000_000
        self.sources=[]
        for i in range(SOURCES):
            self.sources.append(dict(id=token(f'v08/source/{i}'),rgb='RGB'[i%3],
              tx=3_000_000_000+i*1234567,phase=i*7000,
              budget=10000+i*2300,drift=(i%5)-2 if clock_skew else 0,
              source_flow=(i%7)-3,previous=None,prior_delay=None))
        self.emit_tick=0
    def step(self,actual_step_mm,blackout=False):
        self.emit_tick+=CADENCE
        batch=[]
        # Only generator chooses coupling from vehicle movement to symbolic
        # path cells. It is an assumption, not a measured physical law.
        # It uses no metric satellite distances or angles.
        for i,s in enumerate(self.sources):
            vehicle_cells=actual_step_mm//1000
            flow=s['source_flow']
            # Direction changes are a scripted source-local property.
            if (self.emit_tick//CADENCE+i*7)%180>=90:flow=-flow
            receiver_flow=vehicle_cells if i%3==0 else -vehicle_cells if i%3==1 else 0
            s['budget']=max(1,s['budget']+flow+receiver_flow)
            tags,delay=traversal(s['budget'])
            s['tx']+=CADENCE+s['drift']
            ident=token(f"v08/{s['id']}/{self.emit_tick}")
            m=dict(source=s['id'],rgb=s['rgb'],event=ident,previous=s['previous'],
                  tx_local=s['tx'],rx_local=self.rx_origin+self.emit_tick+s['phase']+delay,
                  density=tags)
            s['previous']=ident
            if not blackout and self.r.random()>=self.loss:batch.append(m)
        return sorted(batch,key=lambda m:m['rx_local'])

def error_stats(rows,field):
    v=[abs(r[field]-r['truth_mm'])/1000 for r in rows]
    return dict(mean_abs_m=statistics.mean(v),max_abs_m=max(v),end_signed_error_m=(rows[-1][field]-rows[-1]['truth_mm'])/1000)

def run_case(name,seed,bias=0,noise=0,loss=0,blackout=False,parked=False,
             hidden_start=0,clock_skew=False,shared_replay=False):
    """Closed-loop symbolic route follower: the controller chooses motion
    from reported remaining map length. A planned 20-s halt and speed changes
    test local speed records. It is not a real automobile dynamics controller.
    """
    vehicle=VehicleReceiver(GOAL);only=VehicleReceiver(GOAL)
    channel=SymbolicChannel(seed+1000,loss,clock_skew)
    sensor=random.Random(seed)
    truth=hidden_start;rows=[];raw=[]
    for tick in range(1,901):
        before=vehicle.state()
        if before['arrived']:break
        cap=8000 if tick%85<25 else 14000
        # The map remainder and pilot's simple speed policy determine the next
        # simulated step; no actual truth location is used to stop the car.
        step=0 if parked or 111<=tick<=130 else min(cap,before['remaining_mm'])
        truth+=step
        # Independent vehicle measurement input, with declared noise/bias.
        # True displacement is only used here in the EXTERNAL sensor simulator.
        measured=max(0,step+round(step*bias)+sensor.randint(-noise,noise)) if step else 0
        if shared_replay: measured=step
        vehicle.vehicle(tick,measured);only.vehicle(tick,measured)
        observations=[]
        for marker in channel.step(step,blackout):
            result=vehicle.satellite(marker)
            observations.append(dict(raw=marker,decoded=result))
        s=vehicle.state();baseline=only.state()
        assert tuple(s['origin'])==(0,0,0)
        # With no defined position-reference relation, no fake satellite correction.
        assert s['map_progress_mm']==baseline['map_progress_mm']
        rows.append(dict(local_tick=tick,reported_speed_mm_per_tick=measured,
            simulated_command_mm_per_tick=step,truth_mm=truth,estimate_mm=s['map_progress_mm'],
            speed_only_mm=baseline['map_progress_mm'],remaining_mm=s['remaining_mm'],
            arrived=s['arrived'],source_count=s['source_count'],source_relation_BGR=s['source_relation_BGR'],
            marker_count=len(observations)))
        raw.append(dict(local_tick=tick,vehicle_speed_mm_per_tick=measured,markers=observations))
        if parked and tick>=450:break
    j=vehicle.finish()
    arrived=rows[-1]['arrived']
    report=dict(ticks=len(rows),start_anchor_mm=0,actual_start_mm=hidden_start,
        marker_count=j['journal_events'],source_count=j['source_units'],
        relation_counts=vehicle.relation_counts,full_journal=j,
        estimated_arrival=arrived,actual_destination_error_m=(truth-GOAL)/1000 if arrived else None,
        truth_travel_m=(truth-hidden_start)/1000,estimated_route_progress_m=rows[-1]['estimate_mm']/1000,
        fusion_error=error_stats(rows,'estimate_mm'),speed_only_error=error_stats(rows,'speed_only_mm'),
        identical_map_progress_with_and_without_satellite_stream=True)
    return report,rows,raw

def ambiguity_control():
    """Different hidden map start offsets, identical relative signal path flows
    and same local speed input. No geographic satellite reference supplied.
    Model-specific identifiability control, not a claim about actual GPS."""
    a,rows_a,raw_a=run_case('A',987,shared_replay=True)
    b,rows_b,raw_b=run_case('B',987,hidden_start=150000,shared_replay=True)
    assert raw_a==raw_b
    assert [r['estimate_mm'] for r in rows_a]==[r['estimate_mm'] for r in rows_b]
    return dict(identical_full_input_streams=True,identical_estimated_progress=True,
                true_start_offsets_m=[0,150],
                destination_errors_m=[a['actual_destination_error_m'],b['actual_destination_error_m']])

def run():
    out=ROOT/'results';out.mkdir(exist_ok=True)
    config=[
       ('ideal',dict(seed=8)),
       ('moderate',dict(seed=8,bias=.002,noise=70,loss=.05,clock_skew=True)),
       ('moderate_blackout',dict(seed=8,bias=.002,noise=70,loss=.05,clock_skew=True,blackout=True)),
       ('speed_plus_1pct',dict(seed=8,bias=.01,noise=70,loss=.05,clock_skew=True)),
       ('speed_minus_1pct',dict(seed=8,bias=-.01,noise=70,loss=.05,clock_skew=True)),
       ('wrong_start_150m',dict(seed=8,hidden_start=150000)),
       ('halt_control',dict(seed=8,parked=True,loss=.05,clock_skew=True))]
    report=dict(route_m=GOAL/1000,receiver_origin=[0,0,0],
        assumptions=['Known route start on map and fixed route topology; no independent turn choice.',
          'Vehicle mean speed per local nominal second is independent simulated sensor input. Forward movement only.',
          'Closed-loop simulated movement from estimated remaining distance, not vehicle dynamics or real driving.',
          'Map provides externally determined metric distance; receiver progresses by additive local records.',
          'Artificial Fibonacci traversal-time units and scripted relative flows; no physical density-to-distance or carrier-frequency law.',
          'Arrival intervals provide a marker-density proxy, not a measured radio carrier Doppler shift.',
          'Private clock origins; optional source rate skews, losses; no globally synchronized time in receiver.',
          'No independent metric association between satellite observations and map positions; no satellite correction invented.'],
        scenarios={},ambiguity_control=ambiguity_control())
    for name,args in config:
        summary,rows,raw=run_case(name,**args)
        report['scenarios'][name]=summary
        # Reproducible archives; each raw record keeps receiver inputs and decoded marker results.
        for prefix,items in [('Fahrt',rows),('Marker',raw)]:
            data=''.join(json.dumps(r,separators=(',',':'))+'\n' for r in items).encode()
            (out/f'{prefix}_{name}.jsonl.gz').write_bytes(gzip.compress(data,mtime=0))
        print(name,json.dumps(summary),flush=True)
    a=report['scenarios']['moderate'];b=report['scenarios']['moderate_blackout']
    assert a['fusion_error']==b['fusion_error']
    assert a['actual_destination_error_m']==b['actual_destination_error_m']
    report['matched_blackout_control']=dict(identical_map_errors=True,
                      marker_counts=[a['marker_count'],b['marker_count']])
    (out/'Ergebnisse.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print('AMBIGUITY',report['ambiguity_control'],flush=True)
if __name__=='__main__':run()
