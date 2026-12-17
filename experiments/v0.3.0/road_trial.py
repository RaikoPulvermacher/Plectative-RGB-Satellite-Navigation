#!/usr/bin/env python3
"""Real mapped road, synthetic broadcasts. Existing v0.1/v0.2 inference cores unchanged.
No coordinates, scene time or true road progress are sent to either receiver.
Generator: kinematic satellite model v0.1, actual moving road geometry.
Calibration atlas: independent simulated moving reference receivers, matched broadcast events.
This is not a real GNSS recording or a validated navigation system.
"""
from pathlib import Path
import math, json, random, gzip, statistics, bisect, hashlib
from collections import Counter
from dataclasses import asdict,replace
import test_navigation as world
import Plektativ_RGB_Navigation as numeric
import Plektativ_RGB_Lokaler_Nullpunkt as symbolic

ROOT=Path(__file__).parent
ROAD=json.loads((ROOT/'route.json').read_text())
D=ROAD['distance_meters']; T=ROAD['duration_seconds']; SPEED=D/T
R=world.RE; C=world.C; F=world.F
coords=ROAD['coordinates_lon_lat']
world.LAT=math.radians(coords[0][1]); world.LON=math.radians(coords[0][0])
xy=[(R*math.cos(world.LAT)*(math.radians(lon)-world.LON), R*(math.radians(lat)-world.LAT)) for lon,lat in coords]
cum=[0.]
for a,b in zip(xy,xy[1:]):cum.append(cum[-1]+math.dist(a,b))
# Normalized to the route service's reported distance.
cum=[d*D/cum[-1] for d in cum]
def point(s):
    s=max(0.,min(D,s))
    i=min(bisect.bisect_right(cum,s)-1,len(cum)-2)
    a,b=xy[i],xy[i+1]; u=(s-cum[i])/(cum[i+1]-cum[i])
    return tuple(x+u*(y-x) for x,y in zip(a,b))
def lonlat(s):
    x,y=point(s)
    return [math.degrees(world.LON+x/(R*math.cos(world.LAT))),math.degrees(world.LAT+y/R)]
def clamp(s):return min(D,max(0.,s))
def opaque(label):return hashlib.sha256(label.encode()).hexdigest()[:20]
def ra(sid):return random.Random(20261217+int(sid[1:])*941)
def broadcast(t0,t1,k,center,velocity,receiver_id,scenario):
    jitter,fn,pn,drift,loss=world.SCENARIOS[scenario]
    rng=random.Random(opaque(f'{receiver_id}/{scenario}/{k}'))
    clock=random.Random(opaque(f'clock/{receiver_id}/{scenario}'))
    rx0=clock.randrange(10**14,10**15); rate=1+clock.uniform(-drift,drift)*1e-6
    rxosc=clock.uniform(-fn,fn); rxgain=clock.uniform(-pn,pn)
    packets=[]; truths={}; sym=[]
    for sat in world.SAT:
        sid,ch,_,slot=sat
        sr=ra(sid); tx0=sr.randrange(10**14,10**15); txrate=1+sr.uniform(-drift,drift)*1e-6
        txosc=sr.uniform(-fn,fn); prev=None; visible=[]; prior=None
        def dist(t):
            x,y=point(center+velocity*(t-t1))
            return world.distance(sat,x,y,t)
        for ix,t in enumerate((t0,t1)):
            d,h=dist(t); ident=opaque(f'event/{k}/{sid}/{ix}')
            if h>0:
                vr=(dist(t+0.05)[0]-dist(t-0.05)[0])/.1
                dop=-F*vr/C
                lev=-20*math.log10(d/world.ALT)
                visible.append(d)
                if rng.random()>=loss:
                    rot=(k+slot+ix)%3
                    tx=tx0+round(t*1e9*txrate)
                    rx=rx0+round((t+d/C)*1e9*rate+rng.gauss(0,jitter))
                    tf=round((F+txosc)*1000)
                    rf=round((F+txosc+dop+rxosc+rng.gauss(0,fn))*1000)
                    measured_power=lev+rxgain+rng.gauss(0,pn)
                    p=numeric.Marker(sid,ch,ident,prev,rot,(numeric.CHANNEL[ch]*numeric.UNITS[rot]).terms,
                          tx,rx,tf,rf,round(measured_power*1000),True)
                    packets.append(p)
                    # Only measured fields are quantized, never a truth label.
                    fband='high' if rf>tf else 'low' if rf<tf else 'nominal'
                    pb='normal' if prior is None else 'high' if measured_power>prior else 'low' if measured_power<prior else 'normal'
                    sym.append(symbolic.Marker(sid,ch,opaque(f'local/{receiver_id}/{k}'),ident,prev,
                              tx,rx,'nominal',fband,pb,rot,symbolic.coded(ch,rot),True))
                    prior=measured_power
            prev=ident
        if len(visible)==2:truths[sid]='naehert' if visible[1]<visible[0] else 'entfernt' if visible[1]>visible[0] else 'gleich'
    rng.shuffle(packets); rng.shuffle(sym)
    return packets,sym,truths

def symbolic_map(decoded,atlas):
    # New adapter: same-source relation comparison, plektative counts, no coordinates.
    q=decoded['sources']
    if not q:return {'state':'no_evidence','candidates':[]}
    scores={}
    for key,ref in atlas.items():
        terms=(0,0,0)
        for s in q.keys() & ref['sources'].keys():
            a,b=q[s],ref['sources'][s]
            if a['relation']!='offen' and a['relation']==b['relation'] and a['rgb']==b['rgb']:
                terms=symbolic.plus(terms,symbolic.UNIT[symbolic.SIGN[a['rgb']]])
        scores[key]=sum(terms)
    best=max(scores.values(),default=0)
    if not best:return {'state':'no_evidence','candidates':[]}
    keys=sorted(k for k,v in scores.items() if v==best)
    return {'state':'unique' if len(keys)==1 else 'ambiguous','candidates':keys,'matched_sources':best}

def measure(out,target,sites):
    cand=out['candidates']; nearest=min(sites,key=lambda name:abs(sites[name]-target))
    err=abs(sites[cand[0]]-target) if len(cand)==1 else None
    return {'state':out['state'],'nearest_in_candidates':nearest in cand,
            'nearest_correct':len(cand)==1 and cand[0]==nearest,
            'error_route_m':err,'candidate_count':len(cand),
            'estimate_m':sites[cand[0]] if len(cand)==1 else None,'candidates':cand}

def summarize(records,method):
    ds=[r[method] for r in records]; errs=[r['error_route_m'] for r in ds if r['error_route_m'] is not None]
    return dict(windows=len(ds),unique=sum(r['state']=='unique' for r in ds),
                ambiguous=sum(r['state']=='ambiguous' for r in ds),
                no_evidence=sum(r['state']=='no_evidence' for r in ds),
                nearest_correct=sum(r['nearest_correct'] for r in ds),
                nearest_in_candidates=sum(r['nearest_in_candidates'] for r in ds),
                mean_error_m=round(statistics.mean(errs),3) if errs else None,
                max_error_m=round(max(errs),3) if errs else None,
                destination_window=ds[-1])

def run():
    # 53 road candidates ~100 m apart; never send these distance labels to decoder.
    sites={opaque(f'road-site/{i}'):D*i/52 for i in range(53)}
    ts=[T*i/40 for i in range(41)]
    records=[]; summary={}
    for scenario in world.SCENARIOS:
        runs=[]; stationary=[]; correct=Counter(); visible=set(); changes=0
        for k,t in enumerate(ts):
            t0=t-1; s=SPEED*t; p,sp,truth=broadcast(t0,t,k,s,SPEED,'car-'+scenario,scenario)
            decoded=symbolic.decode_window(sp)
            assert decoded['origin']==(0,0,0)
            for sid,rel in truth.items():
                got=decoded['sources'].get(sid,{}).get('relation','offen')
                correct['total']+=1
                correct['right' if got==rel else 'open' if got=='offen' else 'wrong']+=1
            now={m.source for m in p}
            if k:changes+=len(now-visible)+len(visible-now)
            visible=now
            atlas={}; satlas={}
            for name,position in sites.items():
                rp,rs,_=broadcast(t0,t,k,position,SPEED,'reference-'+name,scenario)
                atlas[name]=numeric.relations(rp)
                satlas[name]=symbolic.decode_window(rs)
            n=numeric.localize(p,atlas)
            y=symbolic_map(decoded,satlas)
            # Negative control: independent car stationary at start, same destination/time windows.
            np,ns,_=broadcast(t0,t,k,0,0,'stationary-'+scenario,scenario)
            nd=symbolic.decode_window(ns)
            zero={'window':k,'truth_m':0,'numeric':measure(numeric.localize(np,atlas),0,sites),
                  'symbolic':measure(symbolic_map(nd,satlas),0,sites)}
            stationary.append(zero)
            rec={'scenario':scenario,'window':k,'truth_m':s,'truth_lon_lat':lonlat(s),
                 'sources_visible':len(now),'numeric':measure(n,s,sites),'symbolic':measure(y,s,sites),
                 'decoded':decoded,'raw_numeric_markers':[asdict(a) for a in p],
                 'raw_symbolic_markers':[asdict(a) for a in sp],
                 'truth_relation_evaluation_only':truth, 'stationary_control':zero}
            runs.append(rec);records.append(rec)
        summary[scenario]={'relations':dict(correct),'visible_source_transitions_including_packet_loss':changes,
                           'numeric_atlas':summarize(runs,'numeric'),'symbolic_atlas':summarize(runs,'symbolic'),
                           'stationary_numeric':summarize(stationary,'numeric'),
                           'stationary_symbolic':summarize(stationary,'symbolic')}
        print(scenario,json.dumps(summary[scenario],ensure_ascii=False),flush=True)
    # no atlas: exact existing decoder has no absolute map location at all
    report={'route_m':D,'generator_duration_s':T,'generator_constant_speed_kmh':SPEED*3.6,
            'route_reference_count':len(sites),'reference_spacing_m':D/52,'windows_per_scenario':len(ts),
            'local_origin':[0,0,0],'calibration':'Synthetic independent moving reference receivers, same broadcasts, same assumed speed and road; favourable and not a deployment. Generator only uses scene elapsed time, world geometry, kinematic range/Doppler. No global time or coordinates in decoder.',
            'without_atlas':'v0.2 decoder yields source relation, not position, speed, height, or arrival. No computed destination flag.',
            'scenarios':summary,'site_lookup_evaluator_only':sites}
    (ROOT/'results'/'Ergebnisse.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    with gzip.open(ROOT/'results'/'Fahrt_Rohdaten.jsonl.gz','wt',encoding='utf-8') as f:
        for record in records:f.write(json.dumps(record,ensure_ascii=False)+'\n')

if __name__=='__main__':run()
