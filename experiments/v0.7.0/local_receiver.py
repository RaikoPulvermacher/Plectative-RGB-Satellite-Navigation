"""v0.7: event-driven, additive source fusion, independent local clocks.
No global timestamp, ephemeris, location, map, angles or true range as inputs.
Research concept: Destiny Rai-Ko Pulvermacher; AI-supported prototype, PORL.
"""
from stream_fusion import Receiver, Marker, ORIGIN, source_term, FIB

# Proposed calibration, NOT a derived TdR law: successive density layers
# have widths proportional to the Fibonacci sequence in units of 100 km.
# Construct widths via repeated addition, independent of geometry.
BASE_WIDTH = 100_000
WIDTHS = [BASE_WIDTH, BASE_WIDTH]
while len(WIDTHS) < len(FIB):
    WIDTHS.append(WIDTHS[-1] + WIDTHS[-2])

def density_band(prefix):
    if not prefix or tuple(prefix) != FIB[:len(prefix)]:
        return None
    low = sum(WIDTHS[:len(prefix)-1])
    return low, low + WIDTHS[len(prefix)-1]

def sign(v):
    return 'nearer' if v < 0 else 'farther' if v > 0 else 'unchanged'

class LocalReceiver:
    def __init__(self):
        self.core = Receiver('prime')
        self.origin = ORIGIN
        self.last = {}
        self.first = {}
        self.relations = {}
    def receive(self, m, density=()):
        """Only receive local markers, measured frequency and optional ordered tags."""
        self.core.feed(Marker(m.source,m.rgb,m.event,m.previous,m.tx_local,
                             m.rx_local,tuple(density),source_term(m.rgb)))
        prev = self.last.get(m.source)
        first = self.first.setdefault(m.source,m)
        self.last[m.source] = m
        tx_span = None if prev is None else m.tx_local-prev.tx_local
        rx_span = None if prev is None else m.rx_local-prev.rx_local
        difference = None if prev is None else rx_span-tx_span
        freq = m.rx_mhz-m.tx_mhz
        radial = sign(-freq)
        relation = 'open' if difference is None or sign(difference)!=radial else radial
        cumulative = (m.rx_local-first.rx_local)-(m.tx_local-first.tx_local)
        out = dict(origin=self.origin,source=m.source,previous_observed=prev.event if prev else None,
                   missing_link=prev is not None and m.previous!=prev.event,
                   tx_span_ticks=tx_span,rx_span_ticks=rx_span,
                   interval_difference_ticks=difference,cumulative_difference_ticks=cumulative,
                   frequency_difference_mHz=freq,clock_relation=sign(difference) if difference is not None else 'open',
                   frequency_relation=radial,relation=relation,density_band_m=density_band(density))
        self.relations[m.source]=out
        return out
    def finish(self):
        return self.core.finish()
