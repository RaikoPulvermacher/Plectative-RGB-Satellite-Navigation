#!/usr/bin/env python3
"""Zusatztest: ein zusammenhängender, langsamer Fahrweg und wechselnde
sichtbare Satelliten; ohne Fingerabdruck-Atlas im Bewegungsbeobachter.
"""
from test_navigation import *
from dataclasses import asdict

def run(output=Path('results')):
    output.mkdir(exist_ok=True,parents=True)
    records=[]; totals=defaultdict(Counter)
    for scenario in SCENARIOS:
      previous=set()
      for w in range(17):
        # 80 km in 10 h 40 min; langsamer kontinuierlicher Testweg.
        x=-40000+w*5000; y=2000*math.sin(w/5)
        packets=signals(x,y,w,'car',scenario,99100+w*313,clock_seed=99100) # gleiche lokale Uhrparameter in Folgefenstern
        states=track_local(packets)
        current=set(states)
        counts=Counter()
        truth={}
        for sid,v in states.items():
            sat=next(s for s in SAT if s[0]==sid)
            o=obs(sat,x,y,w*2400+18)
            if o is None or abs(o[1])<2:
                target='open'
            else: target='nearer' if o[1]>0 else 'farther'
            truth[sid]=target
            observed=v['state']
            counts['observations']+=1
            if observed in ('nearer','farther'):
                counts['decisive']+=1
                if target==observed: counts['correct']+=1
                else: counts['wrong']+=1
            else: counts['open_or_conflict']+=1
        totals[scenario].update(counts)
        records.append({'scenario':scenario,'window':w,'new':sorted(current-previous),
             'lost':sorted(previous-current),'states':states,'truth_only_for_evaluation':truth,
             'counts':dict(counts),'raw_packets':list(map(asdict,packets))})
        previous=current
    report={'test':'reference-free relative motion classification; no position inference',
            'route_windows':17,'totals':{s:dict(c) for s,c in totals.items()},
            'handover_counts':{s:{k:sum(len(x[k]) for x in records if x['scenario']==s and x['window']>0)
                                 for k in ('new','lost')} for s in SCENARIOS}}
    (output/'Bewegung_und_Satellitenwechsel.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    with gzip.open(output/'Bewegung_Rohdaten.json.gz','wt',encoding='utf-8') as f: json.dump(records,f)
    print(json.dumps(report,indent=2))
if __name__=='__main__': run()
