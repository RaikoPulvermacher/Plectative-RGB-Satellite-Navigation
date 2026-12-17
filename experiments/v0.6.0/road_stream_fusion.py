#!/usr/bin/env python3
"""Real mapped road, synthetic kinematic RF proxies, v0.5 additive plectative stream.
Receiver gets local markers and anonymous simultaneous reference signatures only.
Fibonacci bins are a HYPOTHETICAL encoding of measured proxy features, not actual TdR densities.
No global time/coordinate, orbital model, or true road progress in inference.
Concept: Destiny Rai-Ko Pulvermacher; AI-supported experiment, PORL v1.0.
"""
from pathlib import Path
from dataclasses import dataclass,asdict
from collections import Counter,defaultdict,deque
from itertools import chain
import math,random,json,gzip,statistics
import road_trial as route
import test_navigation as world
import stream_fusion as fusion
ROOT=Path(__file__).parent
D,T,SPEED=route.D,route.T,route.SPEED
C,F,ALT=world.C,world.F,world.ALT
ORIGIN=fusion.ORIGIN
SITES={route.opaque(f'road-site/{i}'):D*i/52 for i in range(53)}
KEYS=tuple(SITES)
# Staggered discrete marker observations of a synthetic RF channel; NOT RF on/off pulses.
CADENCE=2.
SPECS=world.SCENARIOS
FIB=[1,1]
while FIB[-1]<20_000_000_000:FIB.append(FIB[-1]+FIB[-2])
# All bins/mappings are implementation choices. 1/2/3 are categorical signs,
# 0 is absent, Fibonacci magnitudes are symbol codes, not measured densities.
def fibcode(v):
    if v is None:return (0,0)
    if v==0:return (2,1)
    sign=1 if v<0 else 3
    a=abs(v)
    for n in FIB:
        if a<=n:return (sign,n)
    return (sign,FIB[-1])

@dataclass(frozen=True)
class Raw:
    source:str;rgb:str;event:str;previous:str|None
    tx_local:int;rx_local:int;tx_mhz:int;rx_mhz:int;power_mdb:int

class LocalFeatures:
    """Receives raw local markers. No scene time, geometry or road position."""
    def __init__(self):self.old={}
    def receive(self,m):
        q=self.old.get(m.source);self.old[m.source]=m
        valid=q is not None and q.event==m.previous
        return (None if not valid else (m.rx_local-q.rx_local)-(m.tx_local-q.tx_local),
                m.rx_mhz-m.tx_mhz,m.power_mdb,
                None if not valid else m.rx_mhz-q.rx_mhz)
    def marker(self,m,f):
        code=tuple(chain.from_iterable(fibcode(v) for v in f))
        return fusion.Marker(m.source,m.rgb,m.event,m.previous,m.tx_local,m.rx_local,
                code,fusion.source_term(m.rgb))

def geo(sat,t,center,velocity):
    def rng(dt):
        x,y=route.point(center+velocity*dt)
        return world.distance(sat,x,y,t+dt)
    d,h=rng(0)
    if h<=0:return None
    rr=(rng(.05)[0]-rng(-.05)[0])/.1
    return d/C,-F*rr/C,-20*math.log10(d/ALT)

def emission_schedule():
    result=[]
    for i,sat in enumerate(world.SAT):
        k=0;t=CADENCE*i/len(world.SAT)
        while t<=T:
            result.append((t,sat,k));k+=1;t=CADENCE*k+CADENCE*i/len(world.SAT)
    return sorted(result,key=lambda x:x[0])

class Channel:
    """Generator only. Unshared receiver clocks; same simulated broadcast identity."""
    def __init__(self,name,scenario):
        self.jitter,self.fn,self.pn,self.drift,self.loss=SPECS[scenario]
        self.r=random.Random(route.opaque(f'{name}/{scenario}/noise'))
        self.clock=random.Random(route.opaque(f'{name}/{scenario}/clock'))
        self.rx_origin=self.clock.randrange(10**14,10**15)
        self.rx_rate=1+self.clock.uniform(-self.drift,self.drift)*1e-6
        self.rxosc=self.clock.uniform(-self.fn,self.fn);self.rxgain=self.clock.uniform(-self.pn,self.pn)
    def observation(self,sat,k,t,g):
        if g is None or self.r.random()<self.loss:return None
        delay,shift,level=g;sid,rgb,_,_=sat
        sr=route.ra(sid);tx0=sr.randrange(10**14,10**15)
        txrate=1+sr.uniform(-self.drift,self.drift)*1e-6;txosc=sr.uniform(-self.fn,self.fn)
        ident=route.opaque(f'continuous/{sid}/{k}')
        prev=route.opaque(f'continuous/{sid}/{k-1}') if k else None
        return Raw(sid,rgb,ident,prev,tx0+round(t*1e9*txrate),
            self.rx_origin+round((t+delay)*1e9*self.rx_rate+self.r.gauss(0,self.jitter)),
            round((F+txosc)*1000),round((F+txosc+shift+self.rxosc+self.r.gauss(0,self.fn))*1000),
            round((level+self.rxgain+self.r.gauss(0,self.pn))*1000))

def signature(f,mode):
    if mode=='fib':return tuple(fibcode(x) for x in f)
    return tuple(None if x is None else x//b for x,b in zip(f,(100,800,100,500)))

def evidence(query,reference,sid,rgb,mode):
    # Per-candidate source contributions. Only equality of local signatures;
    # candidate labels contain no coordinates. Matching absent features never counts.
    q=signature(query,mode)
    out={}
    for label,ref in reference.items():
        if ref is None:continue
        z=signature(ref,mode)
        terms=(0,0,0);count=0
        for a,b in zip(q,z):
            if a is None or b is None or a==(0,0) or b==(0,0):continue
            if a==b:terms=fusion.plus(terms,fusion.source_term(rgb));count+=1
        if count:out[label]=(terms,count)
    return out

def rank(items):
    # For each source keep latest evidence in the selected marker history.
    latest={}
    for sid,table in items:latest[sid]=table
    scores={}
    for sid,table in latest.items():
        for label,(term,n) in table.items():
            prior=scores.get(label,((0,0,0),0))
            scores[label]=(fusion.plus(prior[0],term),prior[1]+1)
    if not scores:return {'state':'no_evidence','candidates':[]}
    vals={k:(fusion.add_count(v[0]),v[1]) for k,v in scores.items()}
    best=max(vals.values())
    top=sorted(k for k,v in vals.items() if v==best)
    return {'state':'unique' if len(top)==1 else 'ambiguous','candidates':top,'matched_terms':best[0],'matched_sources':best[1]}

class StreamNav:
    """All updates are local-event driven. Reference atlas may be externally supplied."""
    def __init__(self):
        self.core={m:fusion.Receiver(m) for m in ('prime','fibonacci','fixed')}
        self.extract=LocalFeatures()
        self.latest={'fib':deque(maxlen=18),'numeric':deque(maxlen=18)}
        self.pending={m:[] for m in self.core};self.last={m:{'state':'no_evidence','candidates':[]} for m in self.core}
        self.latest_results={};self.seen=0
    def receive(self,m,refs):
        self.seen+=1;f=self.extract.receive(m);marker=self.extract.marker(m,f)
        evfib=evidence(f,refs,m.source,m.rgb,'fib')
        evnum=evidence(f,refs,m.source,m.rgb,'numeric')
        self.latest['fib'].append((m.source,evfib));self.latest['numeric'].append((m.source,evnum))
        # Immediately update, independent of bundle boundaries. All grouping
        # variants archive identical events; optional bundle-only classifier
        # deliberately uses a completed group's evidence as a separate control.
        self.latest_results={'fib_continuous':rank(self.latest['fib']),'numeric_continuous':rank(self.latest['numeric'])}
        for name,c in self.core.items():
            self.pending[name].append((m.source,evfib));before=len(c.bundles);c.feed(marker)
            if len(c.bundles)>before:
                self.last[name]=rank(self.pending[name]);self.pending[name]=[]
        return marker,f,{**self.latest_results,**{f'{k}_bundle':v for k,v in self.last.items()}}
    def finish(self):
        journal={m:c.finish() for m,c in self.core.items()}
        assert all(c.origin==ORIGIN for c in self.core.values())
        assert self.core['prime'].journal==self.core['fixed'].journal==self.core['fibonacci'].journal
        assert self.core['prime'].receipt_order==self.core['fixed'].receipt_order==self.core['fibonacci'].receipt_order
        return journal

def metric(state,target):
    cand=state['candidates'];nearest=min(SITES,key=lambda x:abs(SITES[x]-target))
    choice=cand[0] if len(cand)==1 else None
    return {'state':state['state'],'candidate_count':len(cand),'nearest_correct':choice==nearest,
            'nearest_in_candidates':nearest in cand,'estimate_m':SITES[choice] if choice else None,
            'error_m':abs(SITES[choice]-target) if choice else None,'candidates':cand}

def summarize(rows,method):
    ds=[r['methods'][method] for r in rows];errs=[x['error_m'] for x in ds if x['error_m'] is not None]
    return {'checkpoints':len(ds),'unique':sum(x['state']=='unique' for x in ds),
            'ambiguous':sum(x['state']=='ambiguous' for x in ds),'no_evidence':sum(x['state']=='no_evidence' for x in ds),
            'nearest_correct':sum(x['nearest_correct'] for x in ds),'nearest_in_candidates':sum(x['nearest_in_candidates'] for x in ds),
            'mean_error_m_unique':round(statistics.mean(errs),3) if errs else None,
            'max_error_m_unique':round(max(errs),3) if errs else None,
            'end':{k:v for k,v in ds[-1].items() if k!='candidates'}}

def run():
    out=ROOT/'results';out.mkdir(exist_ok=True)
    schedule=emission_schedule()
    # Geometry is evaluated ONLY outside receiver, with candidate references
    # moving at the assumed route speed. Model-based calibration is optimistic
    # and additional information, not an actual GNSS infrastructure.
    # Cache geometry between scenarios and stationary negative control.
    print('building synthetic channel geometry',flush=True)
    prepared=[]
    for t,sat,k in schedule:
        refs=[geo(sat,t,s,SPEED) for s in SITES.values()]
        car=geo(sat,t,route.clamp(SPEED*t),SPEED)
        stopped=geo(sat,t,0,0)
        if car is not None or stopped is not None:
            prepared.append((t,sat,k,refs,car,stopped))
    summary={};raw=[];checkrows=[]
    methods=('fib_continuous','numeric_continuous','prime_bundle','fibonacci_bundle','fixed_bundle')
    check_times=[T*i/40 for i in range(41)]
    for case,scenario,stationary in [('ideal','ideal',False),('moderate','moderate',False),('stress','stress',False),('stationary_control','moderate',True)]:
        print('stream',case,flush=True)
        car_ch=Channel('query/'+case,scenario)
        reference_channels={s:Channel('reference/'+s,scenario) for s in KEYS}
        extractors={s:LocalFeatures() for s in KEYS};nav=StreamNav()
        # Real arrival order: use modelled arrival time only for the test harness.
        # References are generated on the same broadcast events with independent noise.
        received=[]
        for t,sat,k,geos,car,stop in prepared:
            p=car_ch.observation(sat,k,t,stop if stationary else car)
            refs={}
            for s,g in zip(KEYS,geos):
                q=reference_channels[s].observation(sat,k,t,g)
                refs[s]=extractors[s].receive(q) if q else None
            if p is not None:
                arrival=t+(stop if stationary else car)[0]
                received.append((arrival,p,refs))
        received.sort(key=lambda item:item[0])
        last={m:{'state':'no_evidence','candidates':[]} for m in methods};idx=0;rows=[]
        def checkpoint(t):
            target=0 if stationary else min(D,SPEED*t)
            rows.append({'case':case,'evaluator_time_s':t,'truth_m':target,'received_events':nav.seen,
                         'methods':{m:metric(last[m],target) for m in methods}})
        for arrival,p,refs in received:
            while idx<len(check_times) and check_times[idx]<arrival:
                checkpoint(check_times[idx]);idx+=1
            marker,feat,last=nav.receive(p,refs)
            raw.append({'case':case,'evaluator_arrival_s':arrival,'raw':asdict(p),'fusion_marker':asdict(marker),
                        'local_features':feat,'inference':{m:{'state':r['state'],'candidates':r['candidates']} for m,r in last.items()}})
        while idx<len(check_times):checkpoint(check_times[idx]);idx+=1
        summary[case]={'received_markers':len(received),'source_journals':nav.finish(),'methods':{m:summarize(rows,m) for m in methods}}
        checkrows.extend(rows)
        print(case,{m:{k:v for k,v in summary[case]['methods'][m].items() if k not in ('end',)} for m in methods},flush=True)
    report={'route_m':D,'generator_duration_s':T,'receiver_origin':ORIGIN,'reference_count':len(SITES),
            'reference_spacing_m':D/52,'event_cadence_s_generator_only':CADENCE,'satellite_count':len(world.SAT),
            'no_atlas_result':'v0.5 stream alone preserves source identity and received history; no mapped position or arrival can be inferred without a map association.',
            'assumptions':['Real map route only in external generator/evaluator. Kinematic satellites and simplified RF proxies, not actual GPS receiver measurements.',
                'Fibonacci bins are a proposed coding of the observed local interval/frequency/power/trend; not physical spatial density measurements.',
                'Simultaneous independent synthetic reference receivers at 53 route sites, same assumed speed and broadcast IDs. Model/calibration supplies map association; no global times or coordinates in stream inference.',
                'Continuous event-by-event inference uses latest source contributions in 18 most recent received marker events; no shared time windows. Bundle-only controls use latest completed group.',
                '41 output checkpoints are external evaluator reads only, not receiver sampling windows. Position errors are along the route, not 3D.',
                'Steering and velocity are not inferred. The route is driven by the generator; no closed-loop autonomy.'],
            'results':summary,'anonymous_label_evaluator_lookup_only':SITES}
    (out/'Ergebnisse.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    with gzip.open(out/'Marker_Rohdaten.jsonl.gz','wt',encoding='utf8') as f:
        for x in raw:f.write(json.dumps(x,ensure_ascii=False)+'\n')
    with gzip.open(out/'Kartenvergleich.jsonl.gz','wt',encoding='utf8') as f:
        for x in checkrows:f.write(json.dumps(x,ensure_ascii=False)+'\n')
    print('DONE',flush=True)
if __name__=='__main__':run()
