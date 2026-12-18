#!/usr/bin/env python3
"""TdR density alphabet + external source units + additive plectative RGB +
prime-sized local marker bundles. Symbolic event-stream experiment, not RF.
Concept: Destiny Rai-Ko Pulvermacher; AI-supported implementation. PORL v1.0.
"""
from pathlib import Path
from dataclasses import dataclass,asdict,replace
from collections import Counter,defaultdict
from itertools import cycle,count
import random,json,gzip,hashlib
from Plektativ_RGB_Lokaler_Nullpunkt import ORIGIN,UNIT,SIGN,plus
ROOT=Path(__file__).parent
# Transmitter/outer existence: one ID, regardless of the count of internal markers.
# The two ones are positions in the proposed sequence; neither is called prime.
FIB=(1,1,2,3,5,8,13,21,34,55,89,144,233,377,610)
PRIME=(1,1,2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)
# Hypothetical ordinal density histories. Emission starts at 1.
# Only selected transmitted payload is supplied to inference; true path ID stays outside.
PATHS={
 'A':(1,1,2,3), 'B':(1,1,5), 'C':(1,3,2,1),
 'D':(1,1,2,3,5), 'E':(1,3,8), 'F':(1,8,3),
 'G':(1,2,3,5,8), 'H':(1,5,13), 'I':(1,13,5),
 'J':(1,1,2,3,5,8,13), 'K':(1,21), 'L':(1,34),
}
def add_count(seq):
    n=0
    for v in seq:n+=v
    return n
def token(label):return hashlib.sha256(label.encode()).hexdigest()[:20]
@dataclass(frozen=True)
class Marker:
    source:str
    rgb:str
    event:str
    previous:str|None
    tx_local:int
    rx_local:int
    # Channel payload is deliberately either a full recorded sequence or an
    # additive count; no claim that real radio exposes either density observable.
    density_payload:tuple[int,...]
    term_BGR:tuple[int,int,int]
def source_term(rgb):return UNIT[SIGN[rgb]]
def make_stream(seed,mode,scenario,n=512):
    rng=random.Random(seed)
    colors=dict(zip([token(f'{seed}/source/{i}') for i in range(24)],cycle('RGB')))
    prev={s:None for s in colors}
    tx={s:rng.randrange(100_000,9_000_000) for s in colors};rx=rng.randrange(100_000,9_000_000)
    received=[];truth={};original={};lost=[]
    for i in range(n):
        sid=rng.choice(list(colors));rgb=colors[sid];key=rng.choice(list(PATHS));trace=PATHS[key]
        ident=token(f'{seed}/event/{i}')
        tx[sid]+=rng.randrange(1,20);rx+=rng.randrange(1,20)
        payload=trace if mode=='ordered' else (add_count(trace),)
        m=Marker(sid,rgb,ident,prev[sid],tx[sid],rx,payload,source_term(rgb))
        prev[sid]=ident
        truth[ident]=key;original[ident]=m
        # Both modes share exactly the same random operations.
        if scenario=='loss_duplicate' and rng.random()<.12:lost.append(ident);continue
        received.append(m)
        if scenario=='loss_duplicate' and rng.random()<.18:received.append(m)
        if scenario=='conflict' and rng.random()<.06:
            received.append(replace(m,density_payload=(999,)))
    return received,truth,original,lost

def sizes(method):
    if method=='prime':return cycle(PRIME)
    if method=='fibonacci':return cycle(FIB)
    if method=='ordinary':return count(1)
    if method=='fixed':return cycle((7,))
    if method=='unbundled':return cycle((1,))
    raise ValueError(method)

class Receiver:
    """One local origin, continuously accepts one event at a time.
    No window ID, no global clock, no metric geometry, no majority vote.
    Additive composition only (legacy cyclic multiplication not used).
    Local clocks are retained, never compared between sources.
    Bundles are count-based views over a continuously maintained journal,
    not physical sampling windows. Stable source identity is separate from color.
    """
    def __init__(self,method):
        self.origin=ORIGIN;self.method=method;self.journal={};self.receipt_order=[]
        self.sources={};self.conflicts={};self.duplicate=0
        self.bundles=[];self.pending=[];self.schedule=sizes(method);self.target=next(self.schedule)
    def feed(self,m):
        if m.rgb not in SIGN or m.term_BGR!=source_term(m.rgb):raise ValueError('invalid color provenance')
        if m.source in self.sources and self.sources[m.source]!=m.rgb:raise ValueError('source changed color')
        if m.event in self.journal:
            if self.journal[m.event]!=m:self.conflicts.setdefault(m.event,[]).append(m)
            else:self.duplicate+=1
            return
        self.sources[m.source]=m.rgb;self.journal[m.event]=m;self.receipt_order.append(m.event)
        self.pending.append(m.event)
        if len(self.pending)==self.target:self.close_bundle()
    def close_bundle(self):
        if not self.pending:return
        # Outer units: each identifiable source in the bundle contributes one.
        # Inner event count is separately retained, never confused with source count.
        unique={};events=(0,0,0);sequence=[]
        for ident in self.pending:
            m=self.journal[ident];unique[m.source]=m.rgb
            events=plus(events,m.term_BGR)
            sequence.append(ident)
        outer=(0,0,0)
        for rgb in unique.values():outer=plus(outer,source_term(rgb))
        self.bundles.append({'target_size':self.target,'actual_size':len(sequence),
            'event_ids':sequence,'source_units':sorted(unique),
            'outer_terms_BGR':outer,'inner_event_terms_BGR':events,
            'complete':len(sequence)==self.target})
        self.pending=[];self.target=next(self.schedule)
    def finish(self):
        self.close_bundle()
        unresolved={m.event for m in self.journal.values()
                    if m.previous is not None and m.previous not in self.journal}
        recovered=[x for b in self.bundles for x in b['event_ids']]
        assert recovered==self.receipt_order
        assert self.origin==ORIGIN
        return {'journal_events':len(self.journal),'source_units':len(self.sources),
            'bundles':len(self.bundles),'complete_bundles':sum(b['complete'] for b in self.bundles),
            'largest_bundle':max((b['actual_size'] for b in self.bundles),default=0),
            'duplicates':self.duplicate,'conflicts':len(self.conflicts),
            'missing_predecessors':len(unresolved),'reconstructed_receipt_order':recovered==self.receipt_order,
            'final_source_terms_BGR':self.total_sources()}
    def total_sources(self):
        t=(0,0,0)
        for rgb in self.sources.values():t=plus(t,source_term(rgb))
        return t

def identifiability(receiver,mode,truth):
    # Candidate dictionary is privileged calibration, not derived from real measurements.
    atlas=defaultdict(list)
    for k,path in PATHS.items():atlas[path if mode=='ordered' else (add_count(path),)].append(k)
    acc=Counter()
    for ident,m in receiver.journal.items():
        if ident in receiver.conflicts:acc['conflict_open']+=1;continue
        cand=atlas.get(m.density_payload,[])
        if len(cand)==1:acc['correct_unique' if cand[0]==truth[ident] else 'wrong_unique']+=1
        elif len(cand)>1:acc['ambiguous']+=1
        else:acc['unknown']+=1
    return dict(acc)

def test_summary_collision():
    # The same additive terms can represent different orders.
    # A two-element bundle with same source and same two density payloads,
    # swapped in time, yields identical source/event sums; only full order disambiguates.
    src=token('proof-source')
    a=Marker(src,'R','a',None,1,10,(1,1,5),source_term('R'))
    b=Marker(src,'R','b','a',2,11,(1,3,8),source_term('R'))
    def summary(seq):
        terms=(0,0,0);ss=set();dens=Counter()
        for m in seq:
            terms=plus(terms,m.term_BGR);ss.add(m.source);dens.update(m.density_payload)
        return terms,ss,dens
    assert summary([a,b])==summary([b,a])
    assert [a.event,b.event]!=[b.event,a.event]
    # Two distinct density paths give identical additive count.
    assert PATHS['A']!=PATHS['B'] and add_count(PATHS['A'])==add_count(PATHS['B'])
    return {'same_summary_different_order':True,'same_scalar_different_density_paths':True,
            'example_A':PATHS['A'],'example_B':PATHS['B'],'shared_sum':add_count(PATHS['A'])}

def run():
    out=ROOT/'results';out.mkdir(exist_ok=True)
    records=[];sample=[];aggregate=defaultdict(Counter)
    methods=('prime','fibonacci','ordinary','fixed','unbundled')
    for scenario in ('ideal','loss_duplicate','conflict'):
        for seed in range(1000,1030):
            for mode in ('ordered','additive'):
                stream,truth,original,lost=make_stream(seed,mode,scenario)
                reference=None;ref_acc=None
                for method in methods:
                    r=Receiver(method)
                    for m in stream:r.feed(m)
                    metrics=r.finish();acc=identifiability(r,mode,truth)
                    # Compare journal, source units and classification, not just totals.
                    state=(r.journal,r.receipt_order,r.sources,r.conflicts)
                    if reference is None:reference=state;ref_acc=acc
                    else:assert state==reference and acc==ref_acc
                    assert set(r.journal)==set(original)-set(lost)
                    assert all(r.journal[e]==original[e] for e in r.journal)
                    row={'scenario':scenario,'seed':seed,'channel_mode':mode,'method':method,
                         'expected_events':len(original),'lost_events':len(lost),**metrics,'density_classification':acc}
                    records.append(row)
                    a=aggregate[(scenario,mode,method)]
                    for key in ('expected_events','lost_events','journal_events','source_units','bundles','complete_bundles','duplicates','conflicts','missing_predecessors'):
                        a[key]+=row[key]
                    for key,val in acc.items():a[key]+=val
                    a['runs']+=1;a['max_bundle_size']=max(a['max_bundle_size'],metrics['largest_bundle'])
                    if seed==1000 and method=='prime':
                        sample.append({'scenario':scenario,'mode':mode,'seed':seed,
                                       'received':[asdict(m) for m in stream],'true_paths_evaluator_only':truth,
                                       'bundles':r.bundles,'metrics':metrics})
    report={'total_stream_condition_runs':len(records)//len(methods),'paired_generator_realizations':len(records)//len(methods)//2,'method_evaluations':len(records),
            'events_per_stream':512,'receiver_origin':ORIGIN,'no_world_coordinates':True,
            'no_global_clock':True,'asynchronous_local_event_ingestion':True,
            'no_plektative_multiplication_in_receiver':True,'same_journal_all_methods':True,
            'density_paths':PATHS,'prime_schedule':PRIME,
            'channel_assumptions':{'ordered':'synthetic upper-bound: full ordered density sequence encoded in marker',
                                   'additive':'synthetic lossy channel: sum of ordinal density tokens encoded in marker'},
            'summary_collision':test_summary_collision(),
            'results':[{'scenario':k[0],'mode':k[1],'method':k[2],**dict(v)} for k,v in aggregate.items()]}
    (out/'Ergebnisse.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    with gzip.open(out/'Einzelresultate.jsonl.gz','wt',encoding='utf8') as f:
        for x in records:f.write(json.dumps(x,ensure_ascii=False)+'\n')
    with gzip.open(out/'Marker_Buendel_Beispiele.json.gz','wt',encoding='utf8') as f:json.dump(sample,f,ensure_ascii=False)
    print(json.dumps({k:v for k,v in report.items() if k!='results'},indent=2,ensure_ascii=False))
    for x in report['results']:
        if x['method']=='prime':print(x)
if __name__=='__main__':run()
