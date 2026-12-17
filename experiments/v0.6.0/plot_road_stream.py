from pathlib import Path
import gzip,json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).parent
road=json.loads((root/'route.json').read_text())
with gzip.open(root/'results/Kartenvergleich.jsonl.gz','rt') as f: rows=[json.loads(line) for line in f]
fig=plt.figure(figsize=(12,8),layout='constrained',facecolor='white')
gs=fig.add_gridspec(3,2,width_ratios=[1,1.4])
a=fig.add_subplot(gs[:,0]);ll=road['coordinates_lon_lat']
a.plot(*zip(*ll),color='#93a4b8',lw=6,solid_capstyle='round');a.plot(*zip(*ll),color='#2563eb',lw=2)
a.scatter(*ll[0],s=90,c='#169b62',edgecolor='white',zorder=3);a.scatter(*ll[-1],s=90,c='#224b9b',marker='D',edgecolor='white',zorder=3)
a.annotate('Start\nBad Brückenau',ll[0],xytext=(-8,14),textcoords='offset points',ha='right',fontsize=10)
a.annotate('Ziel\nOberleichtersbach',ll[-1],xytext=(-8,-18),textcoords='offset points',ha='right',va='top',fontsize=10)
a.set_aspect(1/.6388);a.set_xticks([]);a.set_yticks([]);a.margins(.18);a.set_title('Teststrecke · 5,22 km',loc='left',fontweight='bold')
for sp in a.spines.values():sp.set_visible(False)
for k,(case,title) in enumerate([('ideal','Ideal'),('moderate','Moderate Störungen'),('stress','Starke Störungen')]):
 ax=fig.add_subplot(gs[k,1]);v=[r for r in rows if r['case']==case];x=[r['truth_m']/1000 for r in v]
 ax.plot(x,x,color='#2563eb',ls='--',label='Simulierte Wahrheit',lw=1.5)
 for method,color,lab,mark in [('fib_continuous','#dc2626','Fibonacci-Kodierung, fortlaufend','o'),('prime_bundle','#0d9488','Letztes Prim-Bündel','^'),('numeric_continuous','#64748b','Numerische Kontrolle','.')]:
  xs=[r['truth_m']/1000 for r in v if r['methods'][method]['estimate_m'] is not None];ys=[r['methods'][method]['estimate_m']/1000 for r in v if r['methods'][method]['estimate_m'] is not None]
  ax.scatter(xs,ys,c=color,s=19 if mark!='.' else 13,marker=mark,label=lab,alpha=.86)
 ax.set(xlim=(-.13,5.4),ylim=(-.2,5.4),ylabel='Geschätzt (km)',title=title);ax.grid(alpha=.2);ax.set_axisbelow(True)
 if k==0:ax.legend(loc='upper left',fontsize=7.6,frameon=False)
 if k==2:ax.set_xlabel('Tatsächliche simulierte Wegposition (km)')
 else:ax.tick_params(labelbottom=False)
fig.suptitle('v0.6.0 – Straßenfahrt mit plektativem Markerstream',fontsize=16,fontweight='bold')
fig.supxlabel('Nur eindeutige Schätzungen eingezeichnet. Kein echtes GNSS; Fibonacci-Stufen sind hypothetische Signal-Codes, keine gemessenen Raumdichten.',fontsize=8.5,color='#475569')
fig.savefig(root/'results/Fahrt_Ergebnisse.png',dpi=180,bbox_inches='tight',pad_inches=.12)
