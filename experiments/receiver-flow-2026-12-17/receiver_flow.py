#!/usr/bin/env python3
"""Empfaengerzentrierter, symbolischer Umweltfluss.
Original v0.2-Marker und Plektative unveraendert. Kein Weltort, keine globale Uhr,
keine Bahngleichung und kein metrischer Abstand. Die Umgebung ist eine lokale
Abfolge symbolischer Zustandsbaender, deren Aenderung ein synthetischer Kanal
in Marker umsetzt. Keine elektromagnetische Physiksimulation.
"""
from pathlib import Path
from dataclasses import asdict,replace
from collections import Counter,defaultdict,deque
import random,json,gzip,hashlib
import Plektativ_RGB_Lokaler_Nullpunkt as p
ROOT=Path(__file__).parent
ORIGIN=p.ORIGIN
# Receiver-relative named stages only. Front/back are generator states;
# original receiver never receives these directions.
STAGES=('vorne_fern','vorne_mittel','vorne_nah','passiert','hinten_nah','hinten_mittel','hinten_fern')
LATENCY=dict(zip(STAGES,(3,2,1,0,1,2,3)))
POWER={0:'high',1:'high',2:'normal',3:'low'}
COLORS='RGB'
def opaque(label):return hashlib.sha256(label.encode()).hexdigest()[:16]
def local_next(stage,action):
    n=STAGES.index(stage)
    if action=='fluss_vorbei':n=min(n+1,len(STAGES)-1)
    if action=='fluss_zurueck':n=max(n-1,0)
    return STAGES[n]
def relation(a,b):
    return 'naehert' if LATENCY[b]<LATENCY[a] else 'entfernt' if LATENCY[b]>LATENCY[a] else 'gleich'
class Channel:
    """Independent local counters; no external time variable or location input.
    Arrival-interval change generated from change in the *ordinal* delay band.
    RF frequency is a symbolic shift band. Power derived from the delay band.
    Both observable proxies are coupled by design, not independent evidence.
    """
    def __init__(self,rng):
        self.rng=rng;self.rx=p.LocalClock(rng);self.tx={}
    def pair(self,sid,rgb,window,a,b,fault='ideal'):
        rng=self.rng
        if sid not in self.tx:self.tx[sid]=p.LocalClock(rng)
        clock=self.tx[sid]
        aa,bb=LATENCY[a],LATENCY[b];change=bb-aa
        firstid,secondid=(f'{rng.getrandbits(96):024x}' for _ in range(2))
        rot1,rot2=(rng.randrange(3) for _ in range(2))
        tx1=clock.advance(rng.randrange(2,12));rx1=self.rx.advance(rng.randrange(2,12))
        interval=2*change;freq='high' if change<0 else 'low' if change>0 else 'nominal'
        power=POWER[bb]; firstpower=POWER[aa]
        if fault=='moderate':
            if rng.random()<.1:interval=-interval
            if rng.random()<.1:freq=rng.choice(('low','nominal','high'))
            if rng.random()<.1:power=rng.choice(('low','normal','high'))
        if fault=='stress':
            if rng.random()<.27:interval=-interval
            if rng.random()<.27:freq=rng.choice(('low','nominal','high'))
            if rng.random()<.27:power=rng.choice(('low','normal','high'))
        m1=p.Marker(sid,rgb,window,firstid,None,tx1,rx1,'nominal','nominal',
                    firstpower,rot1,p.coded(rgb,rot1),True)
        m2=p.Marker(sid,rgb,window,secondid,firstid,clock.advance(12),self.rx.advance(12+interval),
                    'nominal',freq,power,rot2,p.coded(rgb,rot2),True)
        drop={'ideal':0,'moderate':.04,'stress':.18}[fault]
        return [m for m in (m1,m2) if rng.random()>=drop]

class Receiver:
    """No map, no action input, no environment stage or direction in the core.
    Source-local relation memory; detects a passage candidate from approach ->
    recession (two observed intervals of each). Missing info is not filled in.
    A known goal beacon identity is optional, external map association.
    """
    def __init__(self,goal_sources=()):
        self.origin=ORIGIN;self.goal=set(goal_sources);self.track=defaultdict(lambda:deque(maxlen=6))
        self.confirmed=set();self.goal_reported=False
    def receive(self,packets):
        observations=p.decode_window(packets)
        assert observations['origin']==self.origin
        passed=[]
        for sid,row in observations['sources'].items():
            rel=row['relation']
            if rel=='offen':continue
            mem=self.track[sid];mem.append(rel)
            # Ignore a single "same" observation, but no interpolation of missing information.
            sig=[x for x in mem if x!='gleich']
            if sid not in self.confirmed and sig[-2:]==['entfernt']*2 and sig[:-2].count('naehert')>=2:
                self.confirmed.add(sid);passed.append(sid)
        terms=(0,0,0)
        for sid in passed:
            terms=p.plus(terms,p.UNIT[p.SIGN[observations['sources'][sid]['rgb']]])
        goal_hit=False
        if not self.goal_reported and self.goal and len(self.confirmed&self.goal)>=2:
            goal_hit=True;self.goal_reported=True
        return {'origin':self.origin,'sources':observations['sources'],'plektative':observations['plektative'],
                'passage_candidates':passed,'passage_terms_BGR':terms,'goal_candidate_event':goal_hit,
                'goal_confirmed_sources':len(self.confirmed&self.goal),
                'absolute_position':'nicht_aus_markern_bestimmbar',
                'speed':'nicht_aus_markern_bestimmbar','heading':'nicht_aus_markern_bestimmbar'}

# 3 ground-reference sources per hypothetical road station. These are NOT
# actual GPS satellites or existing installations. The 24 satellite-like
# traces are a separate set, governed only by their local stage transitions.
def run_case(name,seed,fault,actions,reverse=False,goal_mode=True):
    rng=random.Random(seed);ch=Channel(rng)
    stations={opaque(f'ground/{seed}/{j}/{rgb}'):(j,rgb) for j in range(8) for rgb in COLORS}
    target=5 if not reverse else 2
    goals={sid for sid,(j,rgb) in stations.items() if j==target}
    sats={opaque(f'sat/{seed}/{j}'):COLORS[j%3] for j in range(24)}
    # Satellite local trajectories (in an illustrative category state, no actual orbits).
    satstates={sid:rng.choice(STAGES) for sid in sats}
    # Each station enters the receiver-local front/back band after predecessor
    # stations have slid past. Queue ordering only; no length or metric position.
    pending=deque(range(8) if not reverse else reversed(range(8)))
    active={};completed=set();env_events=[]
    with_goal=Receiver(goals if goal_mode else ())
    satellite_only=Receiver()
    count=Counter(); satcount=Counter(); raw=[]; goal_truth=[]; goal_predictions=[]; passage_truth={}; passage_false=[]
    # One local action per event; no seconds or universal clock. All counters are opaque to receiver.
    for event_no,action in enumerate(actions):
        window=f'L-{rng.getrandbits(96):024x}'
        if action=='fluss_vorbei' or action=='fluss_zurueck':
            if pending and event_no%3==0:
                j=pending.popleft(); active[j]='vorne_fern' if not reverse else 'hinten_fern'
        pack=[];satpack=[];truth={};sat_truth={}
        # Background moving sources can be present even when car stands still.
        for sid,rgb in sats.items():
            a=satstates[sid]
            b=local_next(a,rng.choice(('fluss_vorbei','fluss_zurueck','stationaer')))
            satstates[sid]=b
            q=ch.pair(sid,rgb,window,a,b,fault);satpack.extend(q);sat_truth[sid]=relation(a,b)
        for j,a in list(active.items()):
            # For reverse traversal, the environment flows in the opposite direction.
            b=local_next(a,action);active[j]=b
            if a!='passiert' and b=='passiert':
                passage_truth[j]=event_no
                if j==target:goal_truth.append(event_no)
            for sid,(k,rgb) in stations.items():
                if j==k:
                    pack.extend(ch.pair(sid,rgb,window,a,b,fault));truth[sid]=relation(a,b)
            if (not reverse and b=='hinten_fern') or (reverse and b=='vorne_fern'):
                completed.add(j);del active[j]
        rng.shuffle(pack);rng.shuffle(satpack)
        answer=with_goal.receive(pack); satanswer=satellite_only.receive(satpack)
        for labels,obs,cts in ((truth,answer,count),(sat_truth,satanswer,satcount)):
            for sid,ref in labels.items():
                state=obs['sources'].get(sid,{}).get('relation','offen')
                cts['total']+=1;cts['open' if state=='offen' else 'right' if state==ref else 'wrong']+=1
        for sid in answer['passage_candidates']:
            j=stations[sid][0]
            if j not in passage_truth:passage_false.append((event_no,sid))
        if answer['goal_candidate_event']:goal_predictions.append(event_no)
        raw.append({'case':name,'seed':seed,'fault':fault,'local_event_index_evaluation_only':event_no,
                    'environment_command_evaluation_only':action,'environment_station_stages_evaluation_only':dict(active),
                    'goal_actual_pass_event':bool(goal_truth and goal_truth[-1]==event_no),
                    'ground_packets':[asdict(x) for x in pack],
                    'satellite_packets':[asdict(x) for x in satpack],
                    'ground_inference':answer,'satellite_inference':satanswer})
    return {'case':name,'fault':fault,'seed':seed,'local_events':len(actions),
            'ground_relations':dict(count),'satellite_relations':dict(satcount),
            'goal_actual_pass_events':goal_truth,'goal_candidate_report_events':goal_predictions,
            'goal_detected_after_pass':bool(goal_truth and goal_predictions and goal_predictions[0]>=goal_truth[0]),
            'premature_or_false_goal':bool(goal_predictions and (not goal_truth or goal_predictions[0]<goal_truth[0])),
            'missed_goal':bool(goal_truth and not goal_predictions),
            'false_ground_passage_candidates':len(passage_false),
            'satellite_goal_events':sum(r['satellite_inference']['goal_candidate_event'] for r in raw),
            'origin_all_events_zero':all(r['ground_inference']['origin']==ORIGIN and r['satellite_inference']['origin']==ORIGIN for r in raw),
            'goal_map_association_used':goal_mode},raw

def identical_direction_test():
    # Mirror one local RGB beacon group. Different directions of world flow
    # yield exactly the same ordinal delays, marker bits, local timestamps etc.
    x=Channel(random.Random(90210));y=Channel(random.Random(90210))
    forward=Receiver(('a','b','c'));reverse=Receiver(('a','b','c'))
    s1=list(STAGES);s2=list(reversed(STAGES));checks=[]
    records=[]
    for i in range(len(STAGES)-1):
        a=[];b=[]
        for sid,rgb in zip(('a','b','c'),COLORS):
            a+=x.pair(sid,rgb,f'W{i}',s1[i],s1[i+1]);b+=y.pair(sid,rgb,f'W{i}',s2[i],s2[i+1])
        u=forward.receive(a);v=reverse.receive(b)
        checks.append(a==b and u==v)
        records.append({'event':i,'flow_A':s1[i:i+2],'flow_B':s2[i:i+2],'identical_marker_stream':a==b,
                        'inference_A':u,'inference_B':v,'markers':[asdict(z) for z in a]})
    assert all(checks)
    return {'identical_mirrored_windows':sum(checks),'windows':len(checks),
            'conclusion':'Pure source relations do not identify orientation of flow in this symmetric symbolic model.'},records

def run():
    out=ROOT/'results';out.mkdir(exist_ok=True)
    cases=[('vorwaerts',['fluss_vorbei']*30,False),
           ('rueckwaerts',['fluss_zurueck']*30,True),
           ('halt_vor_ziel',['fluss_vorbei']*9+['stationaer']*21,False),
           ('halt_am_ziel',['fluss_vorbei']*18+['stationaer']*12,False),
           ('vorbei_mit_pause',['fluss_vorbei']*9+['stationaer']*6+['fluss_vorbei']*21,False),
           ('nur_bewegte_umweltquellen',['stationaer']*30,False)]
    results=[]; sample=[]
    for fault in ('ideal','moderate','stress'):
        for name,actions,reverse in cases:
            for i in range(30):
                r,raw=run_case(name,1000+i,fault,actions,reverse)
                results.append(r)
                if i==0:sample.extend(raw)
    aggregate={}
    for fault in ('ideal','moderate','stress'):
        rs=[x for x in results if x['fault']==fault];d={}
        for name,_,_ in cases:
            v=[x for x in rs if x['case']==name]
            d[name]={k:sum(bool(x[k]) for x in v) for k in ('goal_detected_after_pass','premature_or_false_goal','missed_goal','origin_all_events_zero')}
            d[name]['actual_goal_passes']=sum(bool(x['goal_actual_pass_events']) for x in v)
            d[name]['trials']=len(v)
        gr=Counter();sat=Counter()
        for x in rs:gr.update(x['ground_relations']);sat.update(x['satellite_relations'])
        aggregate[fault]={'ground_relations':dict(gr),'satellite_relations':dict(sat),'cases':d,
                          'satellite_goal_events':sum(x['satellite_goal_events'] for x in rs),
                          'false_ground_passage_candidates':sum(x['false_ground_passage_candidates'] for x in rs)}
    mir,mirraw=identical_direction_test()
    assert all(x['origin_all_events_zero'] for x in results)
    assert all(x['satellite_goal_events']==0 for x in results)
    # Separate checks: shifting all local clocks and ordering packets must not change source evidence.
    sample_markers=[p.Marker(**{**m,'term':tuple(m['term'])}) for m in sample[0]['satellite_packets']]
    changed=[replace(m,tx_local=m.tx_local+987654321,rx_local=m.rx_local-3456789) for m in sample_markers]
    assert p.decode_window(sample_markers)==p.decode_window(list(reversed(changed)))
    report={'total_trials':len(results),'total_local_events':sum(x['local_events'] for x in results),'origin':ORIGIN,
            'absolute_world_coordinates':False,'global_clock':False,
            'environment_model':'symbolic ordinal front/pass/rear stages only; no RF propagation physics',
            'satellites_only':'24 moving synthetic sources without map anchors; no goal identity association',
            'optional_ground_beacons':'8 hypothetical stations with 3 RGB sources; target ID provided as extra information',
            'goal_detection':'passage inferred after two approaching and two receding relations for at least 2 of 3 goal beacons; not arrival at exact instant',
            'aggregate':aggregate,'mirror_test':mir,'independent_clock_origin_and_order_test':True,'trials':results}
    (out/'Ergebnisse.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    with gzip.open(out/'Marker_Beispieldaten.jsonl.gz','wt',encoding='utf8') as f:
        for x in sample:f.write(json.dumps(x,ensure_ascii=False)+'\n')
    (out/'Spiegeltest.json').write_text(json.dumps(mirraw,indent=2,ensure_ascii=False),encoding='utf8')
    print(json.dumps({k:v for k,v in report.items() if k!='trials'},indent=2,ensure_ascii=False))
if __name__=='__main__':run()
