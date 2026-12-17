#!/usr/bin/env python3
"""Separate idealisierte Testwelt, Experiment und Evaluation.
Welt kennt Ort/Zeit nur zur Generierung und nachträglichen Fehlerprüfung.
Keine echten GNSS-Daten. Keine Bahnkräfte, SRT oder ART im Generator;
Bahnen sind kinematisch vorgegeben, Funkmodell erster Ordnung.
"""
from __future__ import annotations
from dataclasses import replace,asdict
from collections import Counter,defaultdict
from pathlib import Path
import math,random,json,csv,gzip,argparse
from Plektativ_RGB_Navigation import *
RE=6_371_000.0
ALT=20_200_000.0
C=299_792_458.0
F=1_575_420_000.0
ORBIT=43_082.0
ROT=86_164.0
LAT=math.radians(50)
LON=math.radians(10)
# 3 Gruppen, 8 Satelliten pro Gruppe, versetzte Bahnebenen.
SAT=[(f'S{i:02d}',"RGB"[i//8],i//8,i%8) for i in range(24)]
MODES_LIST=['all','frequency','marker','no_spectrum','red','plain']
SCALES=[100000,10000,1000,100,10,1]
# Empfänger-Zeitjitter ns, relative Frequenzfehler Hz, Spektralrauschen dB,
# unabhängige Uhrenfrequenzfehler ppm, fehlende Pakete.
SCENARIOS={
 'ideal':(0.0,0.0,0.0,0.0,0.0),
 'moderate':(3.0,0.25,0.08,0.002,0.03),
 'stress':(30.0,3.0,0.5,0.05,0.15)}
def pos(x,y,t):
    lat=LAT+y/RE; lon=LON+x/(RE*math.cos(LAT))+2*math.pi*t/ROT
    return (RE*math.cos(lat)*math.cos(lon), RE*math.cos(lat)*math.sin(lon), RE*math.sin(lat))
def satpos(s,t):
    _,_,plane,slot=s
    a=2*math.pi*t/ORBIT+2*math.pi*slot/8+plane*0.19
    inc=math.radians(55); node=2*math.pi*plane/3+0.2
    x,y,z=math.cos(a),math.sin(a)*math.cos(inc),math.sin(a)*math.sin(inc)
    r=RE+ALT
    return (r*(math.cos(node)*x-math.sin(node)*y),r*(math.sin(node)*x+math.cos(node)*y),r*z)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def distance(s,x,y,t):
    # Sender am Sendezeitpunkt, Empfänger näherungsweise zum selben
    # Generatorzeitpunkt; bewusst keine echte GNSS-Genauigkeitsvorhersage.
    p=pos(x,y,t); v=sub(satpos(s,t),p)
    return math.sqrt(dot(v,v)),dot(v,p)
def obs(s,x,y,t):
    d,h=distance(s,x,y,t)
    if h<=0: return None
    vr=(distance(s,x,y,t+0.1)[0]-distance(s,x,y,t-0.1)[0])/0.2
    # Kinematische synthetische Doppler-Näherung; kein ART/SRT-Modell.
    shift=-F*vr/C
    # Spektralpegel-Proxy nur Abstandsdämpfung; kein Funkkanalmodell.
    level=-20*math.log10(d/ALT)
    return d/C,shift,level

def signals(x,y,window,receiver,scenario,seed,cooperative=False,clock_seed=None):
    # Absolutzeiten und Kennungen der Testwelt getrennt: Marker-IDs sind
    # undurchsichtige Tokens, keine kodierten Orte oder Szenenzeiten.
    j,fnoise,pnoise,drift,loss=SCENARIOS[scenario]
    rng=random.Random(seed if clock_seed is None else clock_seed)
    rx_offset=rng.randint(-9_000_000_000_000,9_000_000_000_000)
    rx_rate=rng.uniform(-drift,drift)*1e-6
    rx_osc=rng.uniform(-fnoise,fnoise)
    rx_gain=rng.uniform(-pnoise,pnoise)
    if clock_seed is not None: rng=random.Random(seed)
    packets=[]
    for sat in SAT:
        sid,ch,_,idx=sat
        sr=random.Random(301+int(sid[1:]))
        sx=sr.randint(-20_000_000_000_000,20_000_000_000_000)
        sd=sr.uniform(-drift,drift)*1e-6
        tx_offset_hz=sr.uniform(-fnoise,fnoise)
        predecessor=None
        for seq in range(4):
            t=window*2400+seq*12+sr.uniform(-.13,.13)
            eid=f'{random.Random(130_000*window+1000*int(sid[1:])+seq).getrandbits(64):016x}'
            measurement=obs(sat,x,y,t)
            if measurement is not None and rng.random()>=loss:
                delay,doppler,level=measurement
                rot=(window+seq+idx)%3
                tx=round(t*1e9*(1+sd))+sx
                rx=round((t+delay)*1e9*(1+rx_rate)+rng.gauss(0,j))+rx_offset
                ack=tx+round((2*delay+0.004)*1e9*(1+sd)) if cooperative else None
                packets.append(Marker(sid,ch,eid,predecessor,rot,(CHANNEL[ch]*UNITS[rot]).terms,
                    tx,rx,round((F+tx_offset_hz)*1000),
                    round((F+tx_offset_hz+doppler+rx_osc+rng.gauss(0,fnoise))*1000),
                    round((level+rx_gain+rng.gauss(0,pnoise))*1000),True,ack))
            predecessor=eid
    rng.shuffle(packets)
    return packets

def evaluate(output,windows=9,trials=8,seed=713):
    output.mkdir(parents=True,exist_ok=True)
    self_test()
    r=random.Random(seed)
    stats=defaultdict(Counter)
    details=[]
    test_examples=[]
    handovers=[]
    prior=None
    checks={}
    for scenario in SCENARIOS:
      for spacing in SCALES:
        # Atlas enthält nur Kennungen und lokal aufgenommene Daten. Nur dieser
        # Testtreiber kennt die Lage und kann später den Fehler in Metern prüfen.
        names=[f'P{r.getrandbits(48):012x}' for _ in range(25)]
        xy={name:((i%5-2)*spacing,(i//5-2)*spacing) for i,name in enumerate(names)}
        for w in range(windows):
          atlas={}
          for ai,(name,(x,y)) in enumerate(xy.items()):
            ps=signals(x,y,w,name,scenario,seed+100000*w+1000*ai+3)
            atlas[name]=relations(ps)
          for trial in range(trials):
            # Unabhängige Messwiederholung mit anderen lokalen Uhren.
            target=r.choice(names); tx,ty=xy[target]
            offgrid=bool(trial%2)
            x=tx+(r.uniform(-.39,.39)*spacing if offgrid else 0)
            y=ty+(r.uniform(-.39,.39)*spacing if offgrid else 0)
            ps=signals(x,y,w,'car',scenario,seed+30_000_000+100000*w+trial*519+int(spacing))
            vis={p.source for p in ps}
            if scenario=='moderate' and spacing==10000 and trial==0:
                if prior is not None: handovers.append({'window':w,'new':sorted(vis-prior),'lost':sorted(prior-vis)})
                prior=vis
            for mode in MODES_LIST:
              q=localize(ps,atlas,mode)
              k=(scenario,spacing,mode,'off_grid' if offgrid else 'on_grid')
              z=stats[k]; z['trials']+=1
              candidates=q['candidates']
              if target in candidates: z['truth_in_candidates']+=1
              z[q['state']]+=1
              if q['state']=='unique':
                choice=candidates[0]; px,py=xy[choice]
                err=math.hypot(x-px,y-py)
                z['correct_unique']+=int(choice==target)
                z['error_sum_m']+=err
                z['max_error_m']=max(z['max_error_m'],err)
                z['unique_rgb']+=int(q['evidence']['rgb']=='RGB')
              else: err=None
              details.append({'scenario':scenario,'spacing_m':spacing,'window':w,'trial':trial,'mode':mode,
                'off_grid':offgrid,'target':target,'state':q['state'],'candidates':candidates,
                'error_m':err,'observed_satellites':len(vis),'evidence':q.get('evidence')})
            if scenario=='moderate' and spacing==10000 and w==0 and trial==0:
              # Reordering, identical duplicates, independent shifts of all local clock origins.
              base=localize(ps,atlas)
              changed=[replace(p,tx_tick=p.tx_tick+123_456_789_000,rx_tick=p.rx_tick-700_123_456_789) for p in ps]
              shifted=localize(list(reversed(changed))+changed[:3],atlas)
              assert shifted==base
              checks['independent_clock_origin_packet_order_duplicates']=True
              assert localize([],atlas)['state']=='no_evidence'
              checks['empty_signal_unresolved']=True
              assert localize(ps,atlas,strict=True)['state']=='no_evidence'
              checks['passive_marker_not_mistaken_for_return_ack']=True
              co=signals(x,y,w,'car',scenario,seed+30_000_000+100000*w+trial*519+int(spacing),True)
              assert localize(co,atlas,strict=True)==base
              checks['cooperative_return_ack_keeps_measurements']=True
              if ps:
                p=ps[0]
                try: relations(ps+[replace(p,rx_tick=p.rx_tick+9)])
                except ValueError: checks['contradictory_duplicate_detected']=True
                else: raise AssertionError('conflict not detected')
              test_examples.append({'reference_coordinates_not_for_core':xy,
                    'atlas_raw_example':{name:[asdict(p) for p in signals(*coords,w,name,scenario,seed+100000*w+1000*i+3)] for i,(name,coords) in enumerate(xy.items())},
                    'receiver_raw':list(map(asdict,ps)),'truth_xy_m':[x,y],'result':base})
    rows=[]
    for (scenario,spacing,mode,kind),z in sorted(stats.items()):
        row={'scenario':scenario,'spacing_m':spacing,'mode':mode,'case':kind,
              'trials':z['trials'],'unique':z['unique'],'correct_unique':z['correct_unique'],
              'ambiguous':z['ambiguous'],'no_evidence':z['no_evidence'],
              'truth_in_candidates':z['truth_in_candidates'],'unique_rgb':z['unique_rgb'],
              'mean_error_m_unique':round(z['error_sum_m']/z['unique'],9) if z['unique'] else None,
              'max_error_m_unique':round(z['max_error_m'],9) if z['unique'] else None}
        rows.append(row)
    for scenario in SCENARIOS:
      for spacing in SCALES:
       for kind in ['on_grid','off_grid']:
        a=next(x for x in rows if (x['scenario'],x['spacing_m'],x['mode'],x['case'])==(scenario,spacing,'all',kind))
        b=next(x for x in rows if (x['scenario'],x['spacing_m'],x['mode'],x['case'])==(scenario,spacing,'plain',kind))
        assert {k:v for k,v in a.items() if k!='mode'}=={k:v for k,v in b.items() if k!='mode'}
    checks['plektative_and_plain_counts_equivalent']=True
    report={'seed':seed,'windows':windows,'trials_per_window':trials,'grid_spacings_m':SCALES,
            'scenarios':SCENARIOS,'bands':BANDS,'number_of_queries':len(details)//len(MODES_LIST),
            'number_of_method_evaluations':len(details),'checks':checks,'results':rows,'handover':handovers}
    (output/'Ergebnisse.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    with (output/'Ergebnisse.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
    with gzip.open(output/'Einzelergebnisse.jsonl.gz','wt',encoding='utf-8') as f:
        for row in details: f.write(json.dumps(row,ensure_ascii=False)+'\n')
    with gzip.open(output/'Marker_Rohdaten_Beispiel.json.gz','wt',encoding='utf-8') as f:
        json.dump(test_examples,f,ensure_ascii=False)
    print(json.dumps({k:v for k,v in report.items() if k not in ('results','handover')},indent=2))
    print('Moderate, on-grid, RGB:')
    for row in rows:
        if (row['scenario'],row['mode'],row['case'])==('moderate','all','on_grid'): print(row)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='results');p.add_argument('--windows',type=int,default=9);p.add_argument('--trials',type=int,default=8)
    a=p.parse_args(); evaluate(Path(a.output),a.windows,a.trials)
