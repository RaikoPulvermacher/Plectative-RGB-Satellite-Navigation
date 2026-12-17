from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import json
root=Path(__file__).parent
d=json.loads((root/'results/Ergebnisse.json').read_text())
fig=plt.figure(figsize=(12,7),layout='constrained',facecolor='white')
gs=fig.add_gridspec(2,3,height_ratios=[1,1.2])
for j,(rel,x,title) in enumerate([('Annäherung',.81,'Quelle vorne'),('Passage',.50,'Quelle auf Höhe'),('Entfernung',.19,'Quelle hinten')]):
 a=fig.add_subplot(gs[0,j]);a.set(xlim=(0,1),ylim=(0,1));a.axis('off');a.set_title(title,fontsize=12,fontweight='bold')
 a.plot([.07,.93],[.44,.44],lw=6,color='#cbd5e1',solid_capstyle='round')
 a.add_patch(FancyBboxPatch((.42,.27),.16,.34,boxstyle='round,pad=.02,rounding_size=.05',facecolor='#23344e',edgecolor='none'))
 a.text(.5,.44,'0',fontsize=16,fontweight='bold',color='white',ha='center',va='center')
 a.text(.5,.15,'Empfänger (0,0,0)',ha='center',fontsize=9)
 for c,dy in zip(['#dc2626','#16a34a','#2563eb'],[.71,.78,.85]):a.scatter(x,dy,s=70,c=c,zorder=3)
 if j!=1:a.annotate('',xy=(x-.12,.66),xytext=(x+.1,.66),arrowprops={'arrowstyle':'->','lw':1.7,'color':'#64748b'})
 a.text(.5,.96,rel,ha='center',fontsize=10,color='#475569')
a=fig.add_subplot(gs[1,:]); names=['vorwaerts','rueckwaerts','vorbei_mit_pause','halt_am_ziel']
labels=['Vorbeifahrt vorwärts','Vorbeifahrt rückwärts','Vorbeifahrt mit Pause','Halt genau am Ziel']
for i,(fault,col,lab) in enumerate([('ideal','#2563eb','Ideal'),('moderate','#0d9488','Moderat'),('stress','#64748b','Stark')]):
 vals=[d['aggregate'][fault]['cases'][n]['goal_detected_after_pass'] for n in names]
 b=a.bar([k+(i-1)*.23 for k in range(4)],vals,width=.22,color=col,label=lab)
 a.bar_label(b,padding=2,fontsize=10)
a.set_ylim(0,35);a.set_yticks([0,10,20,30]);a.set_xticks(range(4),labels);a.set_ylabel('Erkannte Zielpassagen (von 30)');a.legend(ncol=3,loc='upper right',frameon=False)
a.grid(axis='y',alpha=.15);a.set_axisbelow(True);a.spines[['top','right']].set_visible(False)
a.set_title('Zusatzversuch mit drei virtuellen Ziel-Referenzsendern (RGB)',loc='left',fontweight='bold')
fig.suptitle('Der Empfänger bleibt der Nullpunkt',fontsize=17,fontweight='bold')
fig.supxlabel('Symbolischer Umweltfluss – keine echte Funkmessung. Pfeile zeigen nur die Metapher, nicht gemessene Richtungen.',fontsize=9,color='#475569')
fig.savefig(root/'results/Umweltfluss.png',dpi=180,bbox_inches='tight',pad_inches=.12)
