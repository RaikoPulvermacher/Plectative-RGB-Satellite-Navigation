#!/usr/bin/env python3
"""Plektative, markerbasierte Signalnavigation – Auswertungskern.

Forschungskonzept: Destiny Rai-Ko Pulvermacher, Tensor der Realitäten.
KI-unterstützte Weiterentwicklung des RGB-Mond-Prototyps vom 17.12.2026.
PORL v1.0, siehe LICENSE.

Keine Weltkoordinaten, Satellitenbahnen, globale Uhr, Lichtgeschwindigkeit,
Gravitations- oder Relativitätsgleichungen in diesem Modul.
Erlaubt: lokale Messintervalle, Vergleich/Bandbildung, Mengen, plektative
Quellenalgebra und Zählen. Keine metrische Rekonstruktion aus dem Nichts:
Die Referenzen sind lokale Messfingerabdrücke mit anonymen Kennungen.
"""
from dataclasses import dataclass
from collections import defaultdict, Counter

@dataclass(frozen=True)
class Plektativ:
    b: int = 0
    g: int = 0
    r: int = 0
    @property
    def terms(self): return self.b, self.g, self.r
    @property
    def mask(self): return int(self.r>0) | (int(self.g>0)<<1) | (int(self.b>0)<<2)
    def __add__(self, other):
        return Plektativ(*(a+b for a,b in zip(self.terms, other.terms)))
    def __mul__(self, other):
        c=[0,0,0]
        for i,a in enumerate(self.terms):
            for j,b in enumerate(other.terms):
                c[(i+j)%3]+=a*b
        return Plektativ(*c)

B,G,R=Plektativ(1,0,0),Plektativ(0,1,0),Plektativ(0,0,1)
UNITS=B,G,R
CHANNEL={'R':R,'G':G,'B':B}
NAMES=('blind','R','G','RG','B','RB','GB','RGB')

@dataclass(frozen=True)
class Marker:
    """Ein am Empfänger gespeicherter Datensatz; beide Uhren bleiben lokal.
    tx_ack ist nur im kooperativen Rückkanal vorhanden; keine GPS-Standardquittung.
    """
    source: str
    channel: str
    event: str
    predecessor: str | None
    rotation: int
    code: tuple[int,int,int]
    tx_tick: int
    rx_tick: int
    tx_frequency_mhz: int
    rx_frequency_mhz: int
    spectral_level_mdb: int
    receiver_confirmed: bool
    tx_ack: int | None = None

    @property
    def key(self): return self.source,self.event

@dataclass(frozen=True)
class Relation:
    # Beide Zeitspuren werden separat differenziert, nie absolut subtrahiert.
    source: str
    event: str
    predecessor: str
    channel: str
    decoded: Plektativ
    local_interval_contrast_ns: int
    frequency_contrast_mhz: int
    spectral_level_mdb: int
    frequency_trend_mhz: int
    @property
    def key(self): return self.source,self.predecessor,self.event

# A priori gewählte, nicht trainierte Bandgrenzen (keine metrische Weltkenntnis).
BANDS=(100, 800, 100, 500) # ns, mHz, milli-dB, mHz
MODES={'all':(0,1,2,3),'frequency':(1,3),'marker':(0,),
       'no_spectrum':(0,1,3),'plain':(0,1,2,3),'red':(0,1,2,3)}

def relations(packets, strict=False):
    """Prüft Zuordnung, Quittung, Wiederholung und verkettete Ereignisse.
    Bei passivem Rundfunk gibt es keine Quittung zurück zum Satelliten:
    nur bestätigten lokalen Empfang. strict=True verlangt Rückkanal.
    """
    done={}
    for p in packets:
        if not p.receiver_confirmed or (strict and p.tx_ack is None): continue
        if p.key in done and done[p.key]!=p:
            raise ValueError(f'Konflikt bei Wiederholung {p.key}')
        if p.channel not in CHANNEL or not 0<=p.rotation<3:
            raise ValueError('Kanal ungültig')
        decoded=Plektativ(*p.code)*UNITS[(-p.rotation)%3]
        if decoded!=CHANNEL[p.channel]: raise ValueError('Kodierung ungültig')
        done[p.key]=p
    out={}
    for p in done.values():
        q=done.get((p.source,p.predecessor))
        if q is None or q.channel!=p.channel: continue
        if not (p.tx_tick>q.tx_tick and p.rx_tick>q.rx_tick): continue
        out[(p.source,q.event,p.event)]=Relation(
            p.source,p.event,q.event,p.channel,CHANNEL[p.channel],
            (p.rx_tick-q.rx_tick)-(p.tx_tick-q.tx_tick),
            p.rx_frequency_mhz-p.tx_frequency_mhz,
            p.spectral_level_mdb,p.rx_frequency_mhz-q.rx_frequency_mhz)
    return out

def features(r):
    return (r.local_interval_contrast_ns, r.frequency_contrast_mhz,
            r.spectral_level_mdb,r.frequency_trend_mhz)

def compare(query, reference, mode='all'):
    """Nur Vergleich der lokal gemessenen Bänder desselben Markers.
    Eine Referenz erhält je übereinstimmendem Band einen Quellenbeitrag.
    Kein metrischer Abstand, keine Koordinaten, kein Fit einer Bahn.
    """
    score=Plektativ()
    plain=0
    sats=set()
    common=0
    for key in query.keys() & reference.keys():
        q,a=query[key],reference[key]
        if q.channel!=a.channel or (mode=='red' and q.channel!='R'): continue
        common+=1
        fv,av=features(q),features(a)
        for k in MODES[mode]:
            # Ganzzahlband; kein kontinuierliches Entfernungsmodell.
            if fv[k]//BANDS[k]==av[k]//BANDS[k]:
                score+=q.decoded
                sats.add(q.source)
                plain+=1
    return {'count':plain if mode=='plain' else sum(score.terms),
            'sources':len(sats),'rgb':NAMES[score.mask],
            'plektativ':score.terms,'common':common}

def localize(packets, atlas, mode='all', strict=False):
    """atlas: {anonyme Referenzkennung: lokale Markerrelationen}.
    Keine aufgelöste Ortsangabe bei Gleichstand oder fehlender Evidenz.
    """
    qs=relations(packets,strict)
    results={name:compare(qs,ref,mode) for name,ref in atlas.items()}
    ranked=sorted(results,key=lambda k:(results[k]['count'],results[k]['sources']),reverse=True)
    if not ranked or not results[ranked[0]]['count']:
        return {'state':'no_evidence','candidates':[],'relations':len(qs)}
    key=lambda k:(results[k]['count'],results[k]['sources'])
    best=[k for k in ranked if key(k)==key(ranked[0])]
    return {'state':'unique' if len(best)==1 else 'ambiguous','candidates':sorted(best),
            'relations':len(qs),'evidence':results[ranked[0]],
            'second_score':results[ranked[1]]['count'] if len(ranked)>1 else None}

def self_test():
    assert G*G==R and G*R==B and R*R==G
    assert (Plektativ(4,1)*G)==Plektativ(0,4,1)
    assert (R+G)+B==R+(G+B)==Plektativ(1,1,1)
    for a in UNITS:
        for i in range(3): assert a*UNITS[i]*UNITS[-i%3]==a

def track_local(packets, strict=False):
    """Referenzkartenfreie relative Bewegungsbeobachtung.
    Nur Vorzeichenvergleich der lokal gemessenen Intervall- und
    Frequenzkontraste; kein Abstand oder Orbit wird daraus errechnet.
    """
    sources=defaultdict(list)
    for r in relations(packets,strict).values(): sources[r.source].append(r)
    result={}
    for sid,rs in sources.items():
        votes=Counter()
        for r in rs:
            a=('farther' if r.local_interval_contrast_ns>BANDS[0] else
               'nearer' if r.local_interval_contrast_ns < -BANDS[0] else 'open')
            b=('nearer' if r.frequency_contrast_mhz>BANDS[1] else
               'farther' if r.frequency_contrast_mhz < -BANDS[1] else 'open')
            votes[a if a==b else 'open' if 'open' in (a,b) else 'conflict']+=1
        ranked=votes.most_common()
        state=ranked[0][0] if len(ranked)==1 or ranked[0][1]>ranked[1][1] else 'open'
        result[sid]={'state':state,'votes':dict(votes),'channel':rs[0].channel}
    return result
