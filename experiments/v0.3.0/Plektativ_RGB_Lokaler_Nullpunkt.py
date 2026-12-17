#!/usr/bin/env python3
"""TdR / lokale plektative Beobachtung v0.2.0 (17.12.2026).
Konzept: Destiny Rai-Ko Pulvermacher; KI-unterstützter symbolischer Test.
PORL v1.0, siehe LICENSE.

Keine globale Uhr, keine räumlichen Weltkoordinaten, keine Bahnen,
keine physikalischen Entfernungsgleichungen, keine ART/SRT/Newton.
Einzige Koordinate: die vom Konzept geforderte lokale Empfänger-Null
als Bezeichnung (0,0,0), nicht als geometrische Rechengröße.

Dies ist bewusst eine synthetische Protokoll-/Informationssimulation,
keine Simulation elektromagnetischer Wellenausbreitung.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict,replace
from collections import Counter,defaultdict
from pathlib import Path
import argparse,random,json,gzip

ORIGIN = (0,0,0)
REL = ('naehert','gleich','entfernt')
SIGN = {'R':'ω','G':'▼','B':'+'}
UNIT = {'+':(1,0,0),'▼':(0,1,0),'ω':(0,0,1)}
COLOR = {(False,False,False):'unbekannt',(True,False,False):'B',
         (False,True,False):'G',(False,False,True):'R',
         (True,True,False):'GB',(True,False,True):'RB',
         (False,True,True):'RG',(True,True,True):'RGB'}

def plus(a,b): return tuple(x+y for x,y in zip(a,b))
def times(a,b):
    # Plektative zyklische Multiplikation; + neutral, ▼·▼=ω.
    table=((0,1,2),(1,2,0),(2,0,1))
    out=[0,0,0]
    for i,x in enumerate(a):
        for j,y in enumerate(b): out[table[i][j]]+=x*y
    return tuple(out)
def coded(channel,rotation):
    return times(UNIT[SIGN[channel]],tuple(UNIT.values())[rotation])
def undo(term,rotation):
    return times(term,tuple(UNIT.values())[(0,2,1)[rotation]])

class LocalClock:
    # Jeder Takt entsteht durch lokale Ereignisse. Kein Taktgeber außerhalb.
    def __init__(self,rng): self.tick=rng.randrange(100_000,1_000_000_000)
    def advance(self,n): self.tick+=n;return self.tick

@dataclass(frozen=True)
class Marker:
    source: str
    rgb: str
    local_window: str     # ID der Aufzeichnung am Empfänger, keine Weltzeit
    event: str            # opake Ereignis-ID
    previous: str | None  # Vorgängermarker derselben Quelle
    tx_local: int         # unveränderter Zähler am Sender
    rx_local: int         # unveränderter Zähler am Empfänger
    tx_frequency_band: str
    rx_frequency_band: str
    spectral_power_band: str
    rotation: int
    term: tuple[int,int,int]
    receipt_logged: bool  # ausschließlich lokale Empfangsbestätigung

def compare(a,b): return 'lower' if a<b else 'higher' if a>b else 'equal'
FREQ={'low':0,'nominal':1,'high':2}
POWER={'low':0,'normal':1,'high':2}
BAND_TO_REL={'lower':'naehert','equal':'gleich','higher':'entfernt'}
FREQ_TO_REL={'higher':'naehert','equal':'gleich','lower':'entfernt'}

def decode_window(packets):
    """Eingang: ausschließlich Marker; keine Labels, Positionen, Weltzeit.
    Lokale Intervallzählungen und qualitative Vergleiche. Keine Berechnung
    eines räumlichen Vektors, einer Entfernung oder eines Winkelwertes.
    """
    received={}
    for p in packets:
        if not p.receipt_logged: continue
        if p.local_window != packets[0].local_window: raise ValueError('Fenster verwechselt')
        if undo(p.term,p.rotation)!=UNIT[SIGN[p.rgb]]: raise ValueError('Quelle nicht bestätigt')
        key=(p.source,p.event)
        if key in received and received[key]!=p: raise ValueError('Widersprüchliches Duplikat')
        received[key]=p
    evidence={}
    fusion={state:(0,0,0) for state in (*REL,'offen')}
    for p in received.values():
        q=received.get((p.source,p.previous))
        if q is None or q.rgb!=p.rgb: continue
        if not (p.tx_local>q.tx_local and p.rx_local>q.rx_local):continue
        interval=BAND_TO_REL[compare(p.rx_local-q.rx_local,p.tx_local-q.tx_local)]
        frequency=FREQ_TO_REL[compare(FREQ[p.rx_frequency_band],FREQ[p.tx_frequency_band])]
        spectral=FREQ_TO_REL[compare(POWER[p.spectral_power_band],POWER[q.spectral_power_band])]
        votes=Counter((interval,frequency,spectral))
        top,n=votes.most_common(1)[0]
        state=top if n>=2 else 'offen'
        # Entschiedene Quellen werden nicht zu einer einzigen Bewegung
        # des Empfängers umgedeutet; ihre Richtungen bleiben separat.
        fusion[state]=plus(fusion[state],undo(p.term,p.rotation))
        evidence[p.source]={'rgb':p.rgb,'relation':state,'marker':interval,
                            'frequency':frequency,'spectral':spectral,
                            'conflicting_features':len(votes)>1}
    return {'origin':ORIGIN,'sources':evidence,
            'plektative':{k:{'terms_BGR':v,'color':COLOR[tuple(x>0 for x in v)]} for k,v in fusion.items()},
            'receiver_speed':'nicht_identifizierbar',
            'receiver_height':'nicht_identifizierbar'}
# Symbolisches Testalphabet. Diese Muster sind ausdrücklich Anregungen
# für einen Protokolltest, keine abgeleiteten oder gemessenen Naturgesetze.
PATTERNS={
 'naehert':(8,'high','high'),
 'gleich':(12,'nominal','normal'),
 'entfernt':(16,'low','low')}
WRONG={'naehert':'entfernt','gleich':'naehert','entfernt':'naehert'}

def make_pair(source,rgb,window,relation,source_clock,receiver_clock,rng,scenario):
    event=lambda: f'{rng.getrandbits(96):024x}'
    a,b=event(),event()
    rotation=rng.randrange(3)
    term=coded(rgb,rotation)
    ts=source_clock.advance(rng.randrange(1,10))
    rs=receiver_clock.advance(rng.randrange(1,10))
    first=Marker(source,rgb,window,a,None,ts,rs,'nominal','nominal','normal',rotation,term,True)
    delay,freq,power=PATTERNS[relation]
    flaw=False
    if scenario=='einzelfehler':
        which=rng.choice(('gap','freq','power'))
        altered=PATTERNS[WRONG[relation]]
        if which=='gap':delay=altered[0]
        elif which=='freq':freq=altered[1]
        else:power=altered[2]
        flaw=True
    elif scenario=='korreliert':
        if rng.random()<.30:
            alt=PATTERNS[WRONG[relation]]
            delay,freq=alt[0],alt[1] # zwei fehlerhafte korrelierte Aussagen
            flaw=True
    elif scenario=='taktabweichung':
        delay+=rng.choice((-6,6))
    r2=rng.randrange(3)
    last=Marker(source,rgb,window,b,a,source_clock.advance(12),receiver_clock.advance(delay),
        'nominal',freq,power,r2,coded(rgb,r2),True)
    if scenario=='ausfall' and rng.random()<.25:return [first], True
    return [first,last],flaw

def run(out,seed=421,windows=160):
    out.mkdir(parents=True,exist_ok=True)
    results={}
    records=[]
    tests={}
    assert times(UNIT['▼'],UNIT['▼'])==UNIT['ω']
    assert plus(plus(UNIT['ω'],UNIT['▼']),UNIT['+'])==(1,1,1)
    rng=random.Random(seed)
    for scenario in ('ideal','einzelfehler','taktabweichung','ausfall','korreliert'):
        sc=Counter()
        recv=LocalClock(rng)
        source_clocks={}
        sources={}
        for color in 'RGB':sources[color]=f'{color}-{rng.getrandbits(32):08x}'
        for _ in range(windows):
            # Eine Auswerteaktion des Empfängers, keine globale Zeitachse.
            window=f'L-{rng.getrandbits(96):024x}'
            old=sources.copy()
            for color in 'RGB':
                if rng.random()<.22:
                    sources[color]=f'{color}-{rng.getrandbits(32):08x}'
                    sc['source_changes']+=1
            packets=[]
            truth={}
            corrupted=[]
            for color,src in sources.items():
                if src not in source_clocks:source_clocks[src]=LocalClock(rng)
                rel=rng.choice(REL);truth[src]=rel
                p,flaw=make_pair(src,color,window,rel,source_clocks[src],recv,rng,scenario)
                packets.extend(p)
                if flaw:corrupted.append(src)
            rng.shuffle(packets)
            decoded=decode_window(packets)
            sc['trials']+=len(truth)
            for s,t in truth.items():
                got=decoded['sources'].get(s,{}).get('relation','offen')
                if got=='offen':sc['unresolved']+=1
                elif got==t:sc['correct']+=1
                else:sc['wrong']+=1
            assert decoded['origin']==ORIGIN
            # Uhrursprünge für jeden Sender separat verschieben.
            if _==0:
                offsets={s:rng.randrange(-9900000,9900000) for s in truth}
                moved=[replace(p,tx_local=p.tx_local+offsets[p.source],rx_local=p.rx_local+10498212) for p in packets]
                assert decode_window(list(reversed(moved))+moved[:2])==decoded
                tests['unabhaengige_uhrurspruenge_reihenfolge_duplikate']=True
            if scenario=='ideal' and _==0:
                p=packets[0]
                try:decode_window(packets+[replace(p,rx_local=p.rx_local+1)])
                except ValueError:tests['widerspruechliches_duplikat_erkannt']=True
                else:raise AssertionError
                base=decoded
                sample=packets[:]
            records.append({'scenario':scenario,'receiver_local_window':window,'packets':[asdict(p) for p in packets],
                'new_sources':sorted(set(sources.values())-set(old.values())),
                'generator_relation_labels':truth,'deliberate_faults':corrupted,'inference':decoded})
        results[scenario]=dict(sc)
    assert results['ideal']['correct']==windows*3
    assert results['einzelfehler']['correct']==windows*3
    assert results['taktabweichung']['correct']==windows*3
    assert results['ausfall'].get('wrong',0)==0
    assert decode_window([])['sources']=={}
    tests['fehlende_information_bleibt_offen']=True
    # Zwei nicht durch Beobachtungen unterscheidbare Interpretationen:
    # Es wird NICHT behauptet, dass diese dieselbe echte Funkmessung erzeugen.
    # Sie zeigen, dass der reine Symbolgenerator keinen Zusammenhang mit
    # metrischer Fahrzeughöhe oder Fahrgeschwindigkeit festgelegt hat.
    worlds=[
      {'interpretation':'Auto steht; Quellen bewegen sich relativ dazu','speed':'0 km/h','height':'100 m'},
      {'interpretation':'Auto bewegt sich; Quellenbewegungen nicht vorgegeben','speed':'90 km/h','height':'900 m'}]
    counterexample={'same_packets':[asdict(p) for p in sample],
                     'distinct_possible_assignments':worlds,'inference':base,
                     'conclusion':'Der Symbolgenerator kennt keine Abbildung von diesen Zahlen auf Marker. Daher keine Identifikation absoluter Werte.'}
    assert decode_window(sample)['receiver_speed']=='nicht_identifizierbar'
    assert decode_window(sample)['receiver_height']=='nicht_identifizierbar'
    tests['absolute_hoehe_geschwindigkeit_nicht_erfunden']=True
    tests['empfaenger_nullpunkt_konstant']=True
    for v in results.values():
        assert v['trials']==sum(v.get(k,0) for k in ('correct','wrong','unresolved'))
    report={'seed':seed,'receiver_origin':ORIGIN,'receiver_windows_per_scenario':windows,
        'total_receiver_local_windows':windows*len(results),'total_source_relations':windows*3*len(results),
        'global_clock':False,'global_coordinates':False,'geometric_generator':False,
        'physical_signal_model':False,'results':results,'tests':tests,
        'counterexample':counterexample}
    (out/'Ergebnisse.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    with gzip.open(out/'Lokale_Marker_Rohdaten.jsonl.gz','wt',encoding='utf-8') as f:
        for record in records:f.write(json.dumps(record,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='counterexample'},indent=2,ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='results');p.add_argument('--seed',type=int,default=421);p.add_argument('--windows',type=int,default=160)
    a=p.parse_args();run(Path(a.output),a.seed,a.windows)
