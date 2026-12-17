from pathlib import Path
import json,gzip,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
root=Path(__file__).parent
road=json.loads((root/'route.json').read_text())
with gzip.open(root/'results/Fahrt_Rohdaten.jsonl.gz','rt') as f: rows=[json.loads(line) for line in f]
fig=plt.figure(figsize=(12,8),layout='constrained',facecolor='white')
gs=fig.add_gridspec(3,2,width_ratios=[1,1.3])
ax=fig.add_subplot(gs[:,0])
ll=road['coordinates_lon_lat']
ax.plot(*zip(*ll),color='#93a4b8',lw=6,solid_capstyle='round',zorder=1)
ax.plot(*zip(*ll),color='#2563eb',lw=2,zorder=2)
ax.scatter(*ll[0],s=90,c='#169b62',edgecolor='white',zorder=3)
ax.scatter(*ll[-1],s=90,c='#224b9b',marker='D',edgecolor='white',zorder=3)
ax.annotate('Start\nBad Brückenau',ll[0],xytext=(-9,13),textcoords='offset points',ha='right',fontsize=10)
ax.annotate('Ziel\nOberleichtersbach',ll[-1],xytext=(-8,-18),textcoords='offset points',ha='right',va='top',fontsize=10)
ax.set_aspect(1/0.6388);ax.set_xticks([]); ax.set_yticks([]);ax.margins(.18);ax.set_title('Echte Straßenroute · 5,22 km',loc='left',fontweight='bold')
for s in ax.spines.values():s.set_visible(False)
for k,(sc,title) in enumerate([('ideal','Ideal'),('moderate','Moderate Störungen'),('stress','Starke Störungen')]):
 a=fig.add_subplot(gs[k,1]); data=[r for r in rows if r['scenario']==sc]
 x=[r['truth_m']/1000 for r in data]
 a.plot(x,x,color='#2563eb',ls='--',lw=1.6,label='Tatsächliche simulierte Position')
 xp=[r['truth_m']/1000 for r in data if r['numeric']['state']=='unique']
 yp=[r['numeric']['estimate_m']/1000 for r in data if r['numeric']['state']=='unique']
 a.scatter(xp,yp,color='#dc682b',s=20,label='Marker/Frequenz-Ortung v0.1')
 missing=[r['truth_m']/1000 for r in data if r['numeric']['state']!='unique']
 a.scatter(missing,[-.17]*len(missing),marker='x',color='#68768a',s=17,label='Nicht eindeutig')
 a.set(xlim=(-.15,5.4),ylim=(-.34,5.4),ylabel='Geschätzt (km)',title=title)
 a.grid(alpha=.22);a.set_axisbelow(True)
 if k==2:a.set_xlabel('Wahre Wegposition (km)')
 else:a.tick_params(labelbottom=False)
 if k==0:a.legend(fontsize=8,loc='upper left',frameon=False)
fig.suptitle('Plektative RGB-Satellitennavigation · virtueller Fahrversuch',fontsize=16,fontweight='bold')
fig.supxlabel('v0.2: 0 eindeutige Ortszuordnungen in den drei Fahrten. Nur synthetische Signale, kein echtes GNSS.',fontsize=9,color='#475569')
fig.savefig(root/'results/Fahrt_Ergebnisse.png',dpi=180,bbox_inches='tight',pad_inches=.15)
