"""v0.8 receiver: local vehicle speed records, known route start and goal,
and additive plectative RGB satellite marker journal. No orbit or global clock.
Research concept: Destiny Rai-Ko Pulvermacher; AI-supported prototype; PORL.
"""
from stream_fusion import Receiver, Marker, ORIGIN, source_term, plus, FIB

class VehicleReceiver:
    def __init__(self,route_length_mm,initial_route_mm=0):
        self.origin=ORIGIN
        self.route_length=route_length_mm
        self.progress=initial_route_mm  # map anchor, not receiver-world coordinate
        self.last_vehicle_tick=0
        self.core=Receiver('prime')
        self.source_last={}
        self.source_relation={}
        self.relation_counts={'compressed':0,'stretched':0,'unchanged':0,'first':0}
    def vehicle(self,local_tick,speed_mm_per_tick):
        # Speed is reported as mean distance per nominal one-second local
        # measurement interval: addition, not a velocity inferred from satellites.
        # Missing intervals are not silently interpolated.
        if local_tick!=self.last_vehicle_tick+1:raise ValueError('missing vehicle tick')
        if speed_mm_per_tick<0:raise ValueError('forward-only route')
        self.last_vehicle_tick=local_tick
        self.progress+=speed_mm_per_tick
        return self.state()
    def satellite(self,m):
        record=Marker(m['source'],m['rgb'],m['event'],m['previous'],
                      m['tx_local'],m['rx_local'],tuple(m['density']),source_term(m['rgb']))
        if record.event in self.core.journal:raise ValueError('duplicate event in trial')
        self.core.feed(record)
        prior=self.source_last.get(record.source)
        self.source_last[record.source]=record
        relation='first';delta=None
        if prior is not None:
            delta=(record.rx_local-prior.rx_local)-(record.tx_local-prior.tx_local)
            relation='compressed' if delta<0 else 'stretched' if delta>0 else 'unchanged'
        self.relation_counts[relation]+=1
        self.source_relation[record.source]=relation
        return dict(relation=relation,tick_difference=delta,missing_previous=prior is not None and record.previous!=prior.event,
                    density_valid=bool(record.density_payload) and record.density_payload==FIB[:len(record.density_payload)])
    def state(self):
        # No metric correction from a symbolic density or a relative signal
        # without an independently calibrated map association.
        remaining=max(0,self.route_length-self.progress)
        terms={k:(0,0,0) for k in ('compressed','stretched','unchanged','first')}
        for s,rel in self.source_relation.items():
            terms[rel]=plus(terms[rel],source_term(self.source_last[s].rgb))
        return dict(origin=self.origin,map_progress_mm=self.progress,
                    remaining_mm=remaining,arrived=remaining==0,
                    source_relation_BGR=terms,source_count=len(self.source_last))
    def finish(self):
        return self.core.finish()
