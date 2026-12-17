"""Optional: matplotlib; Diagramm nur aus Ergebnisdateien."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).parent
r=json.loads((root/'results/Ergebnisse.json').read_text())
b=json.loads((root/'results/Bewegung_und_Satellitenwechsel.json').read_text())
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(1,2,figsize=(11.5,5.4),gridspec_kw={'width_ratios':[1.5,1]})
colors=['#197b7c','#db8b22','#b54455']
names=['Ideal','Moderat','Stark']
for sc,name,c in zip(r['scenarios'],names,colors):
 rows=sorted((x for x in r['results'] if x['scenario']==sc and x['mode']=='all' and x['case']=='on_grid'),key=lambda x:x['spacing_m'])
 axs[0].plot([x['spacing_m'] for x in rows],[100*x['correct_unique']/x['trials'] for x in rows],marker='o',label=name,color=c,lw=2.2)
axs[0].set_xscale('log');axs[0].set_xticks([1,10,100,1000,10000,100000],['1 m','10 m','100 m','1 km','10 km','100 km']);axs[0].set_ylim(-4,105)
axs[0].set_ylabel('Korrekt und eindeutig (%)');axs[0].set_title('A  Wiedererkennung lokaler Referenzorte',loc='left',fontweight='bold',pad=12);axs[0].grid(axis='y',alpha=.2);axs[0].legend(loc='upper left',frameon=False)
for i,(sc,name,c) in enumerate(zip(r['scenarios'],names,colors)):
 vals=b['totals'][sc];axs[1].barh(i,vals['correct'],color=c,height=.56);axs[1].barh(i,vals['open_or_conflict'],left=vals['correct'],color='#aab4bf',height=.56)
 axs[1].text(vals['correct']-3,i,f"{vals['correct']}/{vals['observations']}",ha='right',va='center',color='white',weight='bold')
axs[1].set_yticks(range(3),names);axs[1].invert_yaxis();axs[1].set_xlim(0,160);axs[1].set_title('B  Relative Bewegung ohne Karte',loc='left',fontweight='bold',pad=12);axs[1].set_xlabel('Richtige Entscheidungen / Beobachtungen');axs[1].grid(axis='x',alpha=.18);axs[1].set_axisbelow(True)
fig.suptitle('Plektative RGB-Satellitennavigation – erster synthetischer Test',x=.05,ha='left',fontsize=15,fontweight='bold',y=.98)
fig.text(.05,.037,'1.296 Empfangssituationen · keine globale Uhr im Kern · A: 36 Tests je Stufe/Abstand; B: ein Testpfad je Stufe.\nGrauer Anteil: offen. Keine reale GNSS-Messung, keine kontinuierliche absolute Positionslösung.',fontsize=9,color='#475569')
fig.tight_layout(rect=(.03,.12,.99,.9))
fig.savefig(root/'Plektative_RGB_Satellitennavigation_Ergebnisse.png',dpi=180,bbox_inches='tight',facecolor='white')
