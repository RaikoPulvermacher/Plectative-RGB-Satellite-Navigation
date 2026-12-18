#!/usr/bin/env python3
"""v0.9: original TensorSim shell tables + v0.8 local marker/vehicle core.
Optional independent synthetic reference station and surveyed signal atlas.
No global clock, XYZ, angles, geometric GPS equations or RF Doppler formula
in the estimator. This is a conditional symbolic model, not validated RF physics.

The TensorSim phase-to-propagation adapter and map-cell coupling are NEW
explicit modeling assumptions, not part of the author's original TensorSim.
"""
from pathlib import Path
import json,gzip,random,statistics,bisect
from collections import Counter
from stream_fusion import FIB, token, source_term, plus
from vehicle_receiver import VehicleReceiver

ROOT=Path(__file__).parent
PROFILE=json.loads((ROOT/'tensor_profiles.json').read_text())
GOAL=round(json.loads((ROOT/'route.json').read_text())['distance_meters']*1000)
CELL=10_000 # 10 m simulated survey bins, external calibrated map association
CADENCE=1_000_000 # symbolic event-scheduler ticks, not physical RF seconds
N=12
SOURCES=[token(f'v09/source/{i}') for i in range(N)]
COLOR={s:'RGB'[i%3] for i,s in enumerate(SOURCES)}
LOCATIONS=list(range(0,GOAL+250_000,CELL))
ENDS=[];acc=0
for f in FIB:
    acc+=f;ENDS.append(acc)
MAXPATH=ENDS[-1]

class TensorPath:
    def __init__(self,profile,flat=False):
        self.profile=profile; self.flat=flat
        sh=profile['shell_rows'];self.prefix=[]
        self.flat_costs=None
        if flat=='scale_matched':
            # Match the mean per-cell response over each source's actual
            # surveyed path interval, rather than privilege the tensor scale.
            varied=TensorPath(profile,False)
            self.flat_costs=[]
            extent=LOCATIONS[-1]//CELL
            for i in range(N):
                base=560+i*13
                low=min(base,base+(extent if i%2==0 else -extent))
                high=max(base,base+(extent if i%2==0 else -extent))
                v=varied.prefix[i]
                self.flat_costs.append(max(1,round((v[high]-v[low])/(high-low))))
        # Ordered path traversal. A given traversed cell has a cost determined
        # by the original shell data and the Fibonacci stage. This is an
        # explicitly assumed adapter, not an actual time-of-flight law.
        # The 500 Mpc in the original is NOT converted to road metres.
        # Its dimensionless normalized fields are reused as a laboratory profile.
        for i in range(N):
            p=[0]
            for k in range(MAXPATH):
                stage=bisect.bisect_right(ENDS,k)
                s=sh[(k+i*17)%len(sh)]
                f=FIB[stage]
                if flat:
                    spend=self.flat_costs[i] if self.flat_costs is not None else 10
                else:
                    # Quantization yields symbolic traversal ticks.
                    # Absolute phase-kick magnitude contributes a nonnegative dwell.
                    # Omega and phase are not themselves a measured signal delay.
                    spend=2+f//16+round(6*s['fill'])+round(8*s['alpha'])+round(10*s['omega_eff'])
                    spend+=round(3*s['trichter_depth'])+int(s['drift_ticks'])//16000
                    spend+=round(abs(s.get('delta_phi_tick',0))/512)
                p.append(p[-1]+max(1,spend))
            self.prefix.append(p)
    def path(self,i,n):
        n=max(1,min(MAXPATH-1,n))
        return self.prefix[i][n],FIB[:bisect.bisect_left(ENDS,n)+1]
    def local(self,i,mapped_movement_mm):
        # Hypothetical route-index/relative-path relationship; map location
        # becomes a path-cell count in the external channel ONLY.
        # Alternating signed source responses, NOT measured angles or orbits.
        base=560+i*13
        direction=1 if i%2==0 else -1
        return self.path(i,base+direction*(mapped_movement_mm//CELL))

class Channel:
    def __init__(self,profile,seed,loss=0,jitter=0,rx_skew=0,blackout=False,flat=False):
        self.paths=TensorPath(profile,flat)
        self.r=random.Random(seed);self.loss=loss;self.jitter=jitter
        self.skew=rx_skew;self.blackout=blackout;self.epoch=-1
        self.mobile_origin=self.r.randrange(10**12,10**13)
        self.ref_origin=self.r.randrange(10**12,10**13)
        self.tx_origins=[self.r.randrange(10**12,10**13) for _ in SOURCES]
        self.prev=[None for _ in SOURCES]
        self.flow=[200+i*12 for i in range(N)]
    def emit(self,map_mm):
        self.epoch+=1;tick=self.epoch
        mobiles=[];refs=[]
        for i,sid in enumerate(SOURCES):
            # External common propagation segment changes with source flow;
            # both links share it by construction in the calibrated model.
            # No real orbital elements.
            flow=(i%5)-2
            if (tick+i*11)%160>=80:flow=-flow
            self.flow[i]=max(1,self.flow[i]+flow)
            common,_=self.paths.path(i,self.flow[i])
            local,density=self.paths.local(i,map_mm)
            anchor,_=self.paths.local(i,0)
            event=token(f'v09/{sid}/{tick}')
            t=tick*CADENCE+i*3000
            tx=self.tx_origins[i]+t+tick*((i%5)-2)
            m=dict(source=sid,rgb=COLOR[sid],event=event,previous=self.prev[i],
                tx_local=tx,rx_local=self.mobile_origin+t+common+local+tick*self.skew+self.r.randint(-self.jitter,self.jitter),
                density=density)
            r=dict(source=sid,event=event,rx_local=self.ref_origin+t+common+anchor+self.r.randint(-self.jitter,self.jitter))
            self.prev[i]=event
            # Initial known-start reference measurement retained; independently
            # lost events thereafter. No future/reference truth in the mobile.
            if not self.blackout and (tick==0 or self.r.random()>=self.loss):mobiles.append(m)
            if not self.blackout and (tick==0 or self.r.random()>=self.loss):refs.append(r)
        return sorted(mobiles,key=lambda x:x['rx_local']),sorted(refs,key=lambda x:x['rx_local'])

class PairTracker:
    """Compare local clock differences only for the SAME broadcast identity.
    Clock epochs cancel via each source's initial paired reading.
    Receiver clock-rate difference does not cancel; tested separately.
    No Cartesian positions or global time received here.
    """
    def __init__(self):self.first={}
    def receive(self,mobile,reference):
        ref={(m['source'],m['event']):m for m in reference}
        out={}
        for m in mobile:
            key=(m['source'],m['event'])
            if key not in ref:continue
            d=m['rx_local']-ref[key]['rx_local']
            d0=self.first.setdefault(m['source'],d)
            out[m['source']]=d-d0
        return out

def survey(profile,flat=False):
    """Independent model survey. Known map distances are calibration labels.
    Each pair of sites is measured by distinct simulated local clocks.
    No live true route state is given to the estimator.
    """
    channel=Channel(profile,seed=81073,jitter=1,flat=flat)
    tracker=PairTracker();tracker.receive(*channel.emit(0))
    atlas=[]
    for site in LOCATIONS:
        samples=[tracker.receive(*channel.emit(site)) for _ in range(3)]
        row=[int(statistics.median([s[k] for s in samples])) for k in SOURCES]
        atlas.append((site,row))
    return atlas

class Fusion:
    def __init__(self,atlas):
        self.atlas=atlas
        self.tracker=PairTracker()
    def observe(self,mobile,ref,estimate):
        sig=self.tracker.receive(mobile,ref)
        indices=[i for i,s in enumerate(SOURCES) if s in sig]
        if len(indices)<6 or len({COLOR[SOURCES[i]] for i in indices})<3:
            return dict(state='insufficient',estimate_mm=estimate,pairs=len(indices))
        values=[sig[SOURCES[i]] for i in indices]
        # Additive absolute differences over named sources; no spatial vector
        # or angles. Ranking is one proposed calibration adapter.
        candidates=[]
        for pos,template in self.atlas:
            residual=0
            for i,v in zip(indices,values):residual+=abs(v-template[i])
            candidates.append((residual,pos))
        best=min(r for r,_ in candidates)
        sites=[p for r,p in candidates if r==best]
        # Predeclared tolerance: at most 8 symbolic ticks per source, plus
        # structural ambiguity rejection. No hidden truth-based confidence.
        if best>sum(8 for _ in indices) or len(sites)>1:
            return dict(state='open',estimate_mm=estimate,pairs=len(indices),best_residual=best,
                        candidates_mm=sites)
        low=sites[0];high=low+CELL-1
        corrected=min(high,max(low,estimate))
        return dict(state='resolved',estimate_mm=corrected,pairs=len(indices),best_residual=best,
                    band_mm=[low,high],correction_mm=corrected-estimate)

def errors(rows,key):
    vals=[abs(r[key]-r['truth_mm'])/1000 for r in rows]
    return dict(mean_abs_m=statistics.mean(vals),max_abs_m=max(vals),
                end_signed_m=(rows[-1][key]-rows[-1]['truth_mm'])/1000)

def run_case(name,profile,atlas,seed=8,bias=0,noise=0,loss=0,jitter=0,rx_skew=0,
             aid=True,blackout=False,parked=False,hidden_start=0,flat=False):
    car=VehicleReceiver(GOAL);baseline=VehicleReceiver(GOAL)
    fusion=Fusion(atlas)
    ch=Channel(profile,seed+1000,loss,jitter,rx_skew,blackout,flat)
    sensor=random.Random(seed);truth=hidden_start;rows=[];counts=Counter();raw=[]
    # Original initial start position is ASSUMED. Even if map anchor wrong,
    # tracker anchors to the observed local pair rather than true position.
    m0,r0=ch.emit(truth)
    for m in m0:car.satellite(m)
    if aid:fusion.tracker.receive(m0,r0)
    raw.append(dict(local_tick=0,mobile=m0,reference=r0 if aid else [],sensor_mm=0))
    for tick in range(1,901):
        before=car.state()
        if before['arrived']:break
        cap=8000 if tick%85<25 else 14000
        step=0 if parked or 111<=tick<=130 else min(cap,before['remaining_mm'])
        truth+=step
        measured=max(0,step+round(step*bias)+sensor.randint(-noise,noise)) if step else 0
        car.vehicle(tick,measured);baseline.vehicle(tick,measured)
        m,r=ch.emit(truth)
        for marker in m:car.satellite(marker)
        pred=car.progress
        fix=fusion.observe(m,r,pred) if aid else dict(state='disabled',estimate_mm=pred,pairs=0)
        counts[fix['state']]+=1
        if fix['state']=='resolved':
            counts['changed']+=fix['estimate_mm']!=pred
            lo,hi=fix['band_mm'];counts['band_contains_truth']+=lo<=truth<=hi
        car.progress=fix['estimate_mm']
        assert car.origin==(0,0,0)
        state=car.state()
        rows.append(dict(local_tick=tick,truth_mm=truth,simulated_step_mm=step,
             sensor_mm=measured,estimate_mm=car.progress,speed_only_mm=baseline.progress,
             marker_count=len(m),fix=fix,prediction_before_fix_mm=pred,
             source_relation_BGR=state['source_relation_BGR']))
        raw.append(dict(local_tick=tick,mobile=m,reference=r if aid else [],sensor_mm=measured))
        if parked and tick>=450:break
    j=car.finish()
    arrived=car.state()['arrived']
    return dict(markers=j['journal_events'],source_count=j['source_units'],journal=j,
        local_ticks=len(rows),arrival=arrived,actual_destination_error_m=(truth-GOAL)/1000 if arrived else None,
        truth_travel_m=(truth-hidden_start)/1000,estimated_route_progress_m=car.progress/1000,
        fix_counts=dict(counts),fusion_error=errors(rows,'estimate_mm'),
        speed_only_paired_error=errors(rows,'speed_only_mm'),
        correction_aided=aid,profile_flat=flat),rows,raw

def archive(p,rows):
    data=''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode()
    p.write_bytes(gzip.compress(data,mtime=0))

def run():
    out=ROOT/'results';out.mkdir(exist_ok=True)
    matched=PROFILE['profiles']['matched'];mismatch=PROFILE['profiles']['mismatch']
    atlas=survey(matched);flat_atlas=survey(matched,flat=True);scale_atlas=survey(matched,flat="scale_matched")
    archive(out/'Calibration_Atlas.jsonl.gz',[dict(site_mm=p,source_order=SOURCES,relative_ticks=v) for p,v in atlas])
    archive(out/'Flat_Control_Atlas.jsonl.gz',[dict(site_mm=p,source_order=SOURCES,relative_ticks=v) for p,v in flat_atlas])
    archive(out/'Scale_Matched_Flat_Atlas.jsonl.gz',[dict(site_mm=p,source_order=SOURCES,relative_ticks=v) for p,v in scale_atlas])
    report=dict(route_m=GOAL/1000,origin=[0,0,0],calibration_sites=len(LOCATIONS),
      resolution_m=CELL/1000,scale_matched_flat_costs=TensorPath(matched,'scale_matched').flat_costs,profiles={k:{x:v[x] for x in ('nodes','shell_count','events','event_types','geometry_invariant')} for k,v in PROFILE['profiles'].items()},
      assumptions=['Original TensorSim shell profiles are genuine program outputs; their Mpc scale is not used as a road distance.',
           'NEW hypothetical adapter quantizes fill, alpha, omega_eff, funnel depth, phase and cone kick; additive Fibonacci traversal costs are not a physical law.',
           'A static reference receiver and independently simulated surveyed route atlas are optional extra inputs; common source delay is assumed shared.',
           'Route cells of 10 m map to hypothetical signed source path steps; the receiver sees only raw marker pairs and calibration templates, not true path coordinates.',
           'No SRT/ART/Newton or conventional Doppler formula; original TensorSim itself uses scalar radial shell equations, powers, and multiplication.',
           'A relative marker interval is a proxy, not a radio-carrier measurement. Source- and receiver-clock origins private, receiver-rate drift tested.',
           'Closed-loop forward route-length follower (not physical driving). Speed-only comparator is replay on same drive, or unaided independent run when specified.',
           'No empirical satellite calibration; resolution and possible accuracy conditional on chosen adapter and atlas.'],
      scenarios={})
    mod=dict(bias=.002,noise=70,loss=.05,jitter=2)
    plus1=dict(bias=.01,noise=70,loss=.05,jitter=2)
    minus1=dict(bias=-.01,noise=70,loss=.05,jitter=2)
    config=[
       ('ideal_no_reference',matched,atlas,dict(aid=False)),
       ('moderate_no_reference',matched,atlas,dict(**mod,aid=False)),
       ('moderate_blackout',matched,atlas,dict(**mod,blackout=True)),
       ('moderate_calibrated',matched,atlas,mod),
       ('plus1_no_reference',matched,atlas,dict(**plus1,aid=False)),
       ('plus1_calibrated',matched,atlas,plus1),
       ('minus1_no_reference',matched,atlas,dict(**minus1,aid=False)),
       ('minus1_calibrated',matched,atlas,minus1),
       ('wrong_start_calibrated',matched,atlas,dict(hidden_start=150000)),
       ('halt_calibrated',matched,atlas,dict(loss=.05,jitter=2,parked=True)),
       ('changed_tensor_profile',mismatch,atlas,plus1),
       ('receiver_clock_skew',matched,atlas,dict(**plus1,rx_skew=1)),
       ('flat_control',matched,flat_atlas,dict(**plus1,flat=True)),
       ('scale_matched_flat',matched,scale_atlas,dict(**plus1,flat='scale_matched'))]
    for name,p,a,args in config:
        s,rows,raw=run_case(name,p,a,**args)
        report['scenarios'][name]=s
        archive(out/f'{name}_drive.jsonl.gz',rows)
        archive(out/f'{name}_markers.jsonl.gz',raw)
        print(name,json.dumps({k:s[k] for k in ('markers','local_ticks','actual_destination_error_m','fix_counts','fusion_error','speed_only_paired_error')}),flush=True)
    a=report['scenarios']['moderate_no_reference'];b=report['scenarios']['moderate_blackout']
    assert a['fusion_error']==b['fusion_error'] and a['actual_destination_error_m']==b['actual_destination_error_m']
    report['matched_blackout']=dict(equal_unassisted_route_errors=True,markers=[a['markers'],b['markers']])
    (out/'Ergebnisse.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':run()
