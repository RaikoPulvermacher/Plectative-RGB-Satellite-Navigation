"""Persistent stepping adapter for the supplied ORIGINAL TensorSim.

No new phase/coupling/cone equations. The original source is imported and
its cone loop is suspended after each attempted iteration, keeping its local
variables and RNG state. Each phase step uses the original rot_steps formula.
No physical relation from phase units to RF flight time is asserted.
"""
import ast,dataclasses,hashlib,importlib.util,inspect,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).parent
PROFILE=json.loads((ROOT/'tensor_profiles.json').read_text())

def load_original(path):
    p=Path(path);digest=hashlib.sha256(p.read_bytes()).hexdigest()
    if digest!=PROFILE['source_sha256']:
        raise ValueError(f'Original TensorSim SHA256 mismatch: {digest}')
    spec=importlib.util.spec_from_file_location('original_tensor_sim_live',p)
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
    spec.loader.exec_module(m);return m

def stepped_cones(m):
    # Instrument the ORIGINAL function, not an independently coded rule.
    # Preserve its original loop, every conditional, RNG call and result.
    # Only insert pause/yield at the attempted iteration boundary, including
    # the original non-near continue branch.
    mod=ast.parse(inspect.getsource(m.apply_cone_events))
    fn=mod.body[0];fn.name='resume_original_cone_loop'
    loops=[x for x in fn.body if isinstance(x,ast.For)]
    assert len(loops)==1
    loop=loops[0]
    def marker():
        return ast.Expr(value=ast.Yield(value=ast.Tuple(
            elts=[ast.Name(id='step',ctx=ast.Load()),ast.Name(id='shells',ctx=ast.Load()),
                  ast.Name(id='working',ctx=ast.Load()),ast.Name(id='events',ctx=ast.Load())],ctx=ast.Load())))
    class BeforeContinue(ast.NodeTransformer):
        def visit_Continue(self,node):return [marker(),node]
    loop.body=[BeforeContinue().visit(x) for x in loop.body]
    loop.body.append(marker())
    ast.fix_missing_locations(mod);scope=dict(vars(m))
    exec(compile(mod,inspect.getsourcefile(m.apply_cone_events),'exec'),scope)
    return scope[fn.name]

def cone_rng(m,params,shells):
    # Match the original RNG exactly at the entry to apply_cone_events.
    rng=np.random.default_rng(params.seed)
    for row in shells.itertuples(index=False):
        n=m.choose_occupancy(params.capacity,params.occupancy_mode,rng,int(row.shell),
                             len(shells),params.beta_a,params.beta_b)
        assert n==row.n_in_shell
    return rng

class LiveTensor:
    def __init__(self,m,profile='matched',cone=True):
        self.m=m
        self.params=m.Params() if profile=='standard' else m.Params(**PROFILE['profiles'][profile]['parameters'])
        self.params=dataclasses.replace(self.params,geometry=False,plots=False,
                        cone_mode='simple' if cone else 'off')
        # Original shell construction and original fresh, zero-step phase
        # placement. Cone work is deferred instead of executed up front.
        p0=dataclasses.replace(self.params,rot_steps=0,cone_mode='off')
        self.nodes,self.shells,_,_=m.run_simulation(p0)
        self.initial_phi=self.nodes.phi_tick.to_numpy(copy=True)
        self.node_shell=self.nodes.shell.to_numpy(dtype=int)
        self.omega=self.shells.omega_eff.to_numpy(copy=True)
        self.shells['delta_phi_tick']=0.
        self.kicks=np.zeros(len(self.shells))
        self.drift=np.zeros(len(self.shells))
        self.step_count=0;self.attempts=0;self.events=[]
        self.active_cones=list(m.build_cones(self.shells,self.params.cone_span_shells))
        self.result=None;self.cone_finished=not cone
        self._iter=stepped_cones(m)(self.shells,self.params,cone_rng(m,self.params,self.shells)) if cone else None
        self.snapshot()
    def advance(self):
        # One original dt/rot_steps update. The caller schedules software
        # events; it does not identify this dt with physical vehicle seconds.
        self.step_count+=1
        if not self.cone_finished:
            try:
                step,shells,working,events=next(self._iter)
                self.attempts+=1;assert step==self.attempts-1
                self.kicks=shells.delta_phi_tick.to_numpy(copy=True)
                self.active_cones=list(working)
                self.events=list(events)
            except StopIteration as e:
                self.result=e.value;self.cone_finished=True
        # Original omega_eff*dt*turn_ticks*rot_steps formula, exposed after
        # each step; original modulo and cumulative cone-phase kicks.
        drift=self.omega*self.params.dt*self.params.turn_ticks*self.step_count
        self.drift=drift
        self.shells['drift_ticks']=np.mod(drift,self.params.turn_ticks)
        self.shells['delta_phi_tick']=self.kicks
        self.nodes['phi_tick']=np.mod(self.initial_phi+drift[self.node_shell]+self.kicks[self.node_shell],self.params.turn_ticks)
        return self.snapshot()
    def snapshot(self):
        # The adapter exposes actual raw state, never reinterprets a phase
        # as a physical flight time. The v0.9 comparison can separately
        # consume the native shell arrays under its EXISTING hypothesis.
        payload=self.nodes.phi_tick.to_numpy(dtype='<f8').tobytes()+self.kicks.astype('<f8').tobytes()
        return dict(tensor_step=self.step_count,cone_attempts=self.attempts,events=len(self.events),
              cones=len(self.active_cones),phase_sha256=hashlib.sha256(payload).hexdigest(),
              phase_sample=self.nodes.phi_tick.iloc[:8].tolist(),
              max_absolute_kick=float(np.max(np.abs(self.kicks))),native_drift_ticks=self.shells.drift_ticks.tolist())
    def profile(self):
        return dict(shell_rows=self.shells.to_dict(orient='records'))

def verify(m):
    out={}
    for profile in ('standard','matched','mismatch'):
        live=LiveTensor(m,profile,cone=True)
        n=live.params.cone_events
        initial=live.snapshot()
        for _ in range(n+1):live.advance()
        assert live.attempts==n and live.cone_finished
        p=live.params
        c,e,sh=m.apply_cone_events(live.shells.drop(columns='delta_phi_tick'),
                  p,cone_rng(m,p,live.shells))
        # Original event sequence, final cone partition, final phase kicks.
        rc,re,rs=live.result
        assert rc.equals(c) and re.equals(e)
        assert np.array_equal(live.kicks,sh.delta_phi_tick.to_numpy())
        # No-cone evolution must match original batch formula and placements
        # exactly to numerical tolerance.
        t=LiveTensor(m,profile,cone=False)
        for _ in range(n+1):t.advance()
        ref,_,_,_=m.run_simulation(dataclasses.replace(p,cone_mode='off',rot_steps=n+1))
        assert np.allclose(t.nodes.phi_tick,ref.phi_tick,rtol=0,atol=1e-8)
        out[profile]=dict(nodes=len(live.nodes),shells=len(live.shells),attempts=live.attempts,
              interaction_count=len(live.events),cone_events_match_original=True,
              final_cones_match_original=True,phase_kicks_match_original=True,
              no_cone_phase_match_original=True,live_phase_changed=initial['phase_sha256']!=live.snapshot()['phase_sha256'])
    return out
