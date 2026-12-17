#!/usr/bin/env python3
"""Bilingual working-paper generator. PORL v1.0; see ../LICENSE.
Research concept: Destiny Rai-Ko Pulvermacher; AI-assisted preparation.
Requires reportlab and DejaVu Sans/Serif fonts."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.graphics.shapes import Drawing, Rect, String, Line

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'papers'
FONT=Path('/usr/share/fonts/truetype/dejavu')
for name,fn in [('Sans','DejaVuSans.ttf'),('SansB','DejaVuSans-Bold.ttf'),('Serif','DejaVuSerif.ttf'),('SerifB','DejaVuSerif-Bold.ttf'),('Mono','DejaVuSansMono.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT/fn)))
pdfmetrics.registerFontFamily('Sans',normal='Sans',bold='SansB',italic='Sans',boldItalic='SansB')
pdfmetrics.registerFontFamily('Serif',normal='Serif',bold='SerifB',italic='Serif',boldItalic='SerifB')
D=colors.HexColor('#17263b'); T=colors.HexColor('#226b79'); M=colors.HexColor('#526077'); P=colors.HexColor('#f2f6fa'); L=colors.HexColor('#d6dfe8')
W,H=A4; margin=49; cw=W-2*margin
S={}
def style(name,font,size,leading,color=D,spaceAfter=8,spaceBefore=0,**kw):
    S[name]=ParagraphStyle(name,fontName=font,fontSize=size,leading=leading,textColor=color,spaceAfter=spaceAfter,spaceBefore=spaceBefore,**kw)
style('title','SansB',26,31,spaceAfter=9);style('subtitle','Sans',14,20,M,18);style('eyebrow','SansB',9,12,T,12)
style('h1','SansB',19,24,spaceAfter=13);style('h2','SansB',11.4,15,T,5,11)
style('body','Serif',10.5,15,spaceAfter=8);style('abstract','Serif',10.8,15.8,spaceAfter=10)
style('small','Sans',8.8,12.5,M,7);style('table','Sans',8.7,12.5,spaceAfter=0)
style('thead','SansB',8.7,12.5,colors.white,0)
style('ref','Sans',9,12.8,spaceAfter=11,leftIndent=22,firstLineIndent=-22)
style('mono','Mono',8.5,12,spaceAfter=6)
def par(text,s='body'): return Paragraph(text,S[s])
def link(url,label):return '<link href="'+escape(url)+'" color="#226b79">'+escape(label)+'</link>'
repo='https://github.com/RaikoPulvermacher/Plectative-RGB-Satellite-Navigation'
data1=json.loads((ROOT/'experiments/v0.1.0/results/Ergebnisse.json').read_text())
route=json.loads((ROOT/'experiments/v0.1.0/results/Bewegung_und_Satellitenwechsel.json').read_text())
data2=json.loads((ROOT/'experiments/v0.2.0/results/Ergebnisse.json').read_text())
def table(rows,widths):
    t=Table([[par(str(c),'thead' if i==0 else 'table') for c in r] for i,r in enumerate(rows)],colWidths=widths,hAlign='LEFT',repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),D),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,P]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,-1),.35,L)]))
    return t
def box(txt):
    t=Table([[par(txt)]],colWidths=[cw],hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),P),('LINEBEFORE',(0,0),(0,0),3,T),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),7),('LEFTPADDING',(0,0),(-1,-1),12),('BOX',(0,0),(-1,-1),.5,L)]));return t
def chart(de):
    d=Drawing(cw,173); color=[T,colors.HexColor('#db8b22'),colors.HexColor('#b54455')]
    labels=['1 m','10 m','100 m','1 km','10 km','100 km']
    xs=[42+i*(cw-61)/5 for i in range(6)]
    for q in range(0,37,9):
        y=36+q*2.9;d.add(Line(40,y,cw-16,y,strokeColor=L,strokeWidth=.5));d.add(String(31,y-3,str(q),fontName='Sans',fontSize=8,textAnchor='end',fillColor=M))
    for x,label in zip(xs,labels):d.add(String(x,20,label,fontName='Sans',fontSize=8,textAnchor='middle',fillColor=M))
    for idx,sc in enumerate(('ideal','moderate','stress')):
        vals=sorted([x for x in data1['results'] if x['scenario']==sc and x['mode']=='all' and x['case']=='on_grid'],key=lambda x:x['spacing_m'])
        ys=[36+x['correct_unique']*2.9 for x in vals]
        for x,y,u,v in zip(xs,ys,xs[1:],ys[1:]):d.add(Line(x,y,u,v,strokeColor=color[idx],strokeWidth=2.2))
        for x,y in zip(xs,ys):d.add(Rect(x-2.7,y-2.7,5.4,5.4,fillColor=color[idx],strokeColor=None))
        xx=47+idx*149
        d.add(Line(xx,161,xx+19,161,strokeColor=color[idx],strokeWidth=3))
        d.add(String(xx+24,158,(['Ideal','Moderat','Stark'] if de else ['Ideal','Moderate','Stress'])[idx],fontName='Sans',fontSize=8.5,fillColor=D))
    return d

refs=[
('<b>Pulvermacher, R.</b> (2026). <b>Tensor der Realitäten: Fundament der Natur – Eine Bottom-Up-Beschreibung der Realität.</b> Working Paper v1.04. '+link('https://doi.org/10.5281/zenodo.18727529','DOI 10.5281/zenodo.18727529')+'. '+link('https://github.com/RaikoPulvermacher/Tensor-Realit-ten','GitHub')+'.'),
('<b>Pulvermacher, D. R.-K.</b> (2026). <b>Lokale Struktur von Raum, Gravitation, Zeit und Materie.</b> 16.12.2026, E.2–E.7, pp. 31–34. '+link('https://github.com/RaikoPulvermacher/Lokale-Struktur-Raum-Gravitation-Zeit-Materie','GitHub')+'.'),
('<b>Pulvermacher, D. R.-K.</b> (2026). <b>Plektative RGB-Informationsfusion / Plectative RGB Information Fusion.</b> Working Paper v0.1.0, 17.12.2026. '+link('https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction','GitHub')+'.'),
('<b>Pulvermacher, R.</b> (2026). <b>Tensor-Sim v1.17.1.</b> Research software. '+link('https://doi.org/10.5281/zenodo.18301082','DOI 10.5281/zenodo.18301082')+'.'),
('<b>Pulvermacher, R.</b> (2026). <b>Pulvermacher Open Research License (PORL) v1.0.</b> '+link('https://doi.org/10.5281/zenodo.18757232','DOI 10.5281/zenodo.18757232')+'.'),
('<b>MathBeast</b> (2026). Screenshot in research dialogue, ▼·▼=ω. <b>Pearson, D.</b> Pleccative documentation. '+link('https://pleccative.davep.dev/','Online documentation')+'.'),
('<b>Mortlock, T., Kassas, Z. M.</b> (2021). <b>Assessing Machine Learning for LEO Satellite Orbit Determination in Simultaneous Tracking and Navigation.</b> '+link('https://ece.osu.edu/sites/default/files/2022-09/Assessing_machine_learning_for_LEO_satellite_orbit_determination_in_simultaneous_tracking_and_navigation.pdf','Paper')+'.'),
('<b>Morales, J., Khalife, J., Kassas, Z. M.</b> (2019). <b>Simultaneous tracking of orbcomm LEO satellites and inertial navigation system aiding using Doppler measurements.</b> '+link('https://doi.org/10.1109/vtcspring.2019.8746485','DOI 10.1109/vtcspring.2019.8746485')+'.'),
('<b>Kozhaya, S., Saroufim, J., Kassas, Z. M.</b> (2024). <b>Starlink for PNT: A Trick or a Treat?</b> ION GNSS+ 2024, pp. 3779–3788. '+link('https://doi.org/10.33012/2024.19943','DOI 10.33012/2024.19943')+'.'),
('<b>Wolf et al.</b> (2020). <b>Communication and Ranging System for the Kepler Laboratory Demonstration.</b> ION GNSS+ 2020. '+link('https://doi.org/10.33012/2020.17615','DOI 10.33012/2020.17615')+'.'),
('<b>Sun et al.</b> (2022). <b>Inter-satellite time synchronization and ranging link assignment for autonomous navigation satellite constellations.</b> Advances in Space Research 69(6), 2421–2432. '+link('https://doi.org/10.1016/j.asr.2021.12.039','DOI 10.1016/j.asr.2021.12.039')+'.'),
('<b>Joint Timekeeping of Navigation Satellite Constellation with Inter-Satellite Links</b> (2020). '+link('https://pmc.ncbi.nlm.nih.gov/articles/PMC7038415/','Open article')+'.'),
('<b>Survey on positioning technology based on signal of opportunity from low earth orbit</b> (2025). Frontiers in Physics. '+link('https://doi.org/10.3389/fphy.2025.1592447','DOI 10.3389/fphy.2025.1592447')+'.'),
('<b>Max-Planck-Institut für Gravitationsphysik.</b> <b>Satellitengravimetrie – GRACE Follow-On.</b> '+link('https://www.aei.mpg.de/gracefo','Mission description')+'.'),
('<b>Deutsches Zentrum für Luft- und Raumfahrt.</b> <b>OpSTAR – Optical Synchronized Time and Ranging.</b> '+link('https://www.dlr.de/de/kn/forschung-transfer/projekte/opstar-optical-synchronized-time-and-ranging','Project description')+'.'),
('<b>Pulvermacher, D. R.-K.</b> (2026). <b>Plectative RGB Satellite Navigation.</b> v0.1.0 and v0.2.0, 17.12.2026. '+link(repo,'Source code, raw data, reports and development history')+'.')
]
def build(de):
    lang='DE' if de else 'EN'; story=[]
    def p(a,b):return a if de else b
    def add(a,b=None,st='body'):story.append(par(a if b is None else p(a,b),st))
    def h(a,b):add(a,b,'h1')
    def s(a,b):add(a,b,'h2')
    def t(rows,widths):story.append(table(rows,widths));story.append(Spacer(1,6))
    def br():story.append(PageBreak())
    def note(a,b):add(a,b,'small')
    add('WORKING PAPER / PREPRINT · v0.2.0 · '+lang,st='eyebrow')
    add('Plektative RGB-<br/>Satellitennavigation','Plectative RGB<br/>Satellite Navigation','title')
    add('Lokale Marker, Signalbeziehungen und der Empfänger als eigener Nullpunkt','Local markers, signal relations and the receiver as its own origin','subtitle')
    add('<b>Destiny Rai-Ko Pulvermacher</b><br/>'+link('https://orcid.org/0009-0003-9431-1001','ORCID 0009-0003-9431-1001')+'<br/>'+p('Bürgerforschung · 17. Dezember 2026','Independent citizen research · 17 December 2026'))
    note('Weiterentwicklung des Tensor der Realitäten (TdR) und der plektativen RGB-Raumrekonstruktion [1–3].','Development of the Tensor of Realities (TdR) and plectative RGB spatial reconstruction [1–3].')
    s('Zusammenfassung (Abstract)','Abstract')
    add('Untersucht wird, welche Navigationsinformationen aus lokal gespeicherten Markern, Frequenzverläufen und einer plektativen RGB-Quellenalgebra entstehen können. Version 0.1.0 erzeugt synthetische Messwerte in einer geometrischen Testwelt; ihr Auswertungskern erhält keine globale Uhr, keine Koordinaten und keine Newton-, ART- oder SRT-Gleichungen. In 1.296 Empfangssituationen wurden sechs Varianten ausgewertet (7.776 Bewertungen). Ein separater Bewegungstest ordnete 434 von 437 Quellenrelationen richtig zu, drei blieben offen. Die Wiedererkennung an Referenzorten versagte bei Meterabständen. Version 0.2.0 ersetzt auch die geometrische Testdatenerzeugung durch Symbolmuster und setzt den Empfänger als eigenen Nullpunkt (0,0,0). Bei 2.400 synthetischen Quellenrelationen wurden 2.140 richtig, 146 falsch und 114 offen zugeordnet. Damit wird die Verarbeitung lokaler Beziehungen geprüft, noch keine metrische Geschwindigkeit, Höhe, absolute Position oder Nanometergenauigkeit validiert. [16]',
        'This study investigates navigation information from locally recorded markers, frequency histories and a plectative RGB source algebra. Version 0.1.0 generates synthetic observations in a geometric test world; its inference core receives neither a global clock, coordinates, nor Newtonian, GR or SR equations. Across 1,296 receiver queries, six methods were evaluated (7,776 evaluations). A separate motion test classified 434 of 437 source relations correctly, leaving three unresolved. Recognition of reference sites failed at metre-scale spacing. Version 0.2.0 replaces even geometric data generation with symbolic patterns and treats the receiver as its own origin (0,0,0). Of 2,400 synthetic source relations, 2,140 were correct, 146 wrong and 114 unresolved. The experiments test local relation processing, not metric speed, altitude, absolute position or nanometre accuracy. [16]','abstract')
    note('Schlüsselwörter: TdR; plektative Algebra; RGB; Satellitennavigation; Ereignismarker; lokale Uhr; Doppler.','Keywords: TdR; plectative algebra; RGB; satellite navigation; event markers; local clock; Doppler.')
    story.append(box(p('<b>Status:</b> Nicht begutachtetes Working Paper, v0.2.0. Quellcode, Daten und Berichte unter '+link(repo,'GitHub')+'. Keine eigene DOI. PORL v1.0 [5].','<b>Status:</b> Non-peer-reviewed working paper v0.2.0. Source code, data and reports at '+link(repo,'GitHub')+'. No DOI assigned to this manuscript. PORL v1.0 [5].')))
    br()
    h('Vorwort und Forschungsprogramm','Preface and research programme')
    add('Die Arbeit entstand am 17. Dezember 2026 in direkter Fortführung der Mondbeobachtungs- und RGB-Raumrekonstruktion. Die kleinste Auswertungseinheit ist nicht eine vorgegebene Weltkoordinate, sondern eine lokal gespeicherte Beobachtung mit kennzeichnender Quelle und Ereignismarker. Diese methodische Priorität ergibt sich aus dem Forschungsprogramm des Tensor der Realitäten [1] und der lokalen physikalischen Ausgangsarbeit [2].','This study emerged on 17 December 2026 as a direct continuation of the lunar observation and RGB spatial reconstruction project. The primary unit of inference is not a pre-assigned world coordinate but a locally recorded observation identified by its source and event marker. This methodological priority follows the Tensor of Realities research programme [1] and the local physical research manuscript [2].')
    add('Die Autorin entwickelte den Navigationsgedanken, lokale Uhrspuren, den Wechsel sichtbarer Satelliten, die zusätzliche Frequenzinformation und den Empfänger-Nullpunkt. ChatGPT formalisierte die Versuche, wählte Testparameter, implementierte und prüfte den Code, recherchierte Vergleichsarbeiten und half beim Manuskript. Die Referenzfingerabdrücke, Bandgrenzen, kinematische Testwelt und späteren Symbolmuster sind ausdrücklich Implementierungsentscheidungen, keine von der Autorin nachgewiesenen Naturgesetze.','The author developed the navigation idea, local clock records, changing visible satellites, the additional frequency information and the receiver-local origin. ChatGPT formalized the experiments, selected test parameters, implemented and tested code, compared related literature and helped prepare the manuscript. The reference fingerprints, band boundaries, kinematic test world and subsequent symbolic patterns are explicitly implementation choices, not physical laws established by the author.')
    s('Forschungslinie','Research lineage')
    t([[p('Vorarbeit','Prior work'),p('Rolle','Role')],['Tensor der Realitäten [1]',p('Übergeordnetes konzeptionelles Forschungsprogramm','Overarching conceptual research programme')],[p('Lokale Struktur [2]','Local Structure [2]'),p('Doppelmarker und unveränderte lokale Messspuren, E.2–E.7','Double markers and unmodified local records, E.2–E.7')],[p('RGB-Raumrekonstruktion [3]','RGB spatial reconstruction [3]'),p('Plektative Quellenerhaltung und zyklische Umkodierung','Plectative source preservation and cyclic encoding')],['Tensor-Sim [4]',p('Verwandtes Werkzeug; kein Code übernommen','Related tool; no code reused')],['PORL [5]',p('Originale Forschungs- und Softwarelizenz','Original research and software licence')]], [190,cw-190])
    note('Die lokale Arbeit [2] wird ausschließlich über GitHub referenziert; sie besitzt keine separate DOI. Die PORL-DOI gehört zur Lizenz, nicht zu dieser Arbeit.','The local manuscript [2] is referenced via GitHub only; no separate DOI is assigned. The PORL DOI identifies the licence, not that manuscript.')
    s('Inhalt','Contents')
    t([[p('Abschnitt','Section'),p('Seite','Page')],[p('Entstehungsgeschichte und Methode','Development and method'),'3'],[p('Versuch v0.1.0 – Aufbau und Ergebnisse','Experiment v0.1.0 – design and results'),'4–5'],[p('Versuch v0.2.0 – symbolischer Nullpunkt','Experiment v0.2.0 – symbolic local origin'),'6'],[p('Diskussion und Reproduzierbarkeit','Discussion and reproducibility'),'7'],[p('Literatur und Quellen','References and sources'),'8–9']],[cw-65,65])
    br()
    h('1. Entstehungsgeschichte und Methode','1. Development history and method')
    t([[p('Entwicklungsschritt','Development step'),p('Beitrag','Contribution')],
       [p('Mond → Satelliten','Moon → satellites'),p('Die Autorin überträgt lokale Informationsüberlagerung auf Navigation.','The author transfers local information overlap to navigation.')],
       [p('Lokale Marker','Local markers'),p('Unabhängige Messuhren; physikalische Information wird im lokalen Datensatz erhalten.','Independent measurement clocks; physical information is preserved in each record.')],
       [p('Frequenz und Quellenwechsel','Frequency and source change'),p('Empfangene Frequenzverläufe und Sichtwechsel sollen fortlaufend abgeglichen werden.','Frequency histories and changes in visibility are to be compared continuously.')],
       [p('Recherche und v0.1.0','Literature and v0.1.0'),p('Vergleich mit STAN, Starlink, Kepler, BeiDou und GRACE-FO; erste Python-Tests.','Comparison with STAN, Starlink, Kepler, BeiDou and GRACE-FO; initial Python tests.')],
       [p('Einwand und Nullpunkt','Objection and origin'),p('Die Autorin fragt nach Geometrie im Generator und definiert (0,0,0) als eigenen Empfänger-Nullpunkt.','The author questions geometry in the generator and defines (0,0,0) as the receiver-local origin.')],
       ['v0.2.0',p('Geometrische Testwelt wird durch ein symbolisches Alphabet ersetzt; eigener Forschungszweig eingerichtet.','Geometric test world is replaced by a symbolic alphabet; separate research project established.')]], [175,cw-175])
    note('Rekonstruierte Chronologie, keine vollständige Transkription. Vollständiges Protokoll im Repository [16].','Reconstructed chronology, not a full transcript. Full development record in the repository [16].')
    s('1.1 Plektative Algebra und Informationsherkunft','1.1 Plectative algebra and information provenance')
    story.append(box('B = +, G = ▼, R = ω; G · G = R, G · R = B, R · R = G. <br/> B + G + R ≠ 0.'))
    add('Die zyklische Multiplikation kodiert und dekodiert die drei Quellenterme. Die erhaltende Addition zählt B-, G- und R-Beiträge getrennt. Dies entspricht der im Vorgängerprojekt definierten formalen Gruppenhalbring-Struktur und ist keine Behauptung, alle pleccativen Vorschläge hätten dieselben Additionsregeln [3, 6]. RGB ist Quellenzugehörigkeit, nicht zwangsläufig eine Raumachse oder ein Wahrheitswert.','Cyclic multiplication encodes and decodes the three source terms. Preserving addition counts B, G and R contributions separately. This is the formal group semiring structure defined in the preceding project, not a claim that all pleccative proposals share its addition rules [3, 6]. RGB represents provenance, not necessarily a spatial axis or a truth value.')
    s('1.2 Doppelmarker','1.2 Double markers')
    add('Identische Ereignis-IDs verbinden lokale Sende- und Empfangsspur. Die passive Variante protokolliert lokalen Empfang, die kooperative Variante ergänzt eine Rückkanalquittung. Das ist eine explizite Anpassung des Doppelmarkers [2]; Standard-GPS ist ein Rundfunkverfahren ohne solche Quittung an den Satelliten. Eine Marker-ID stellt keine physikalische Gleichzeitigkeit her.','Matching event IDs connect local transmit and receive records. The passive variant records local reception; the cooperative variant adds a return-channel acknowledgement. This is an explicit adaptation of the double marker [2]; standard GPS is a broadcast system without such an acknowledgement to the satellite. An event ID does not establish physical simultaneity.')
    br()
    h('2. Versuch v0.1.0 – Aufbau','2. Experiment v0.1.0 – design')
    add('Der erste Test trennt synthetische Welt, lokale Messkette und Auswertung. Nur der Generator kennt Koordinaten und Szenenzeit und verwendet vereinfachte Geometrie und Doppler. Bahnen werden kinematisch vorgegeben; weder Newtonsche Bahnintegration noch ART/SRT werden simuliert. Der Kern bekommt ausschließlich lokale Marker und Messwerte. [16]','The first test separates the synthetic world, local measurement chain and inference. Only the generator knows coordinates and scene time and uses simplified geometry and Doppler. Orbits are prescribed kinematically; neither Newtonian orbit integration nor GR/SR is simulated. The inference core receives local markers and measurement values only. [16]')
    t([[p('Parameter','Parameter'),p('Konfiguration','Configuration')],[p('Satelliten','Satellites'),p('24; drei RGB-Gruppen; 20.200 km Testbahnhöhe','24; three RGB groups; 20,200 km test orbit altitude')],[p('Beobachtungsfenster','Observation windows'),p('9; 8 Abfragen je Fenster; Seed 713','9; 8 queries per window; seed 713')],[p('Referenzorte','Reference sites'),p('25 anonyme Kennungen je Konfiguration; 1 m bis 100 km Rasterabstand','25 anonymous IDs per configuration; grid spacing 1 m to 100 km')],[p('Merkmale','Features'),p('Intervallkontrast, Frequenzkontrast, Spektralpegel, Frequenztrend','Interval contrast, frequency contrast, spectral level, frequency trend')],[p('Bandbreiten','Band widths'),'100 ns; 0.8 Hz; 0.1 dB; 0.5 Hz'],[p('Vergleichsvarianten','Comparison methods'),p('Gesamt, Frequenz, Marker, ohne Spektrum, nur R, einfaches Zählen','All, frequency, marker, no spectrum, R only, plain count')]], [154,cw-154])
    s('2.1 Störgrößen','2.1 Perturbations')
    t([[p('Stufe','Level'),p('Zeitjitter','Jitter'),p('Frequenz','Frequency'),p('Pegel','Level'),p('Uhr / ppm','Clock / ppm'),p('Verlust','Loss')],['Ideal','0 ns','0 Hz','0 dB','0','0%'],[p('Moderat','Moderate'),'3 ns','0.25 Hz','0.08 dB','±0.002','3%'],[p('Stark','Stress'),'30 ns','3 Hz','0.5 dB','±0.05','15%']], [90,77,82,75,92,cw-416])
    s('2.2 Auswertungsprinzip','2.2 Inference principle')
    add('Lokale Zeitintervalle werden jeweils innerhalb derselben Uhr gebildet und anschließend verglichen. Identische Markerrelationen an Referenzorten und Fahrzeug liefern Übereinstimmungen in Messbändern, die plektativ gezählt werden. Der Kern entscheidet über Referenzkennungen, nicht über metrische Koordinaten. Ein weiterer Test klassifiziert die relative Quellbewegung ohne Referenzatlas anhand des Vorzeichenvergleichs von Intervall- und Frequenzkontrast.','Local intervals are formed within each clock and then compared. Matching marker relations from reference sites and the vehicle yield matches in measurement bands, counted plectatively. The core selects reference IDs, not metric coordinates. A separate test classifies relative source motion without a reference atlas by comparing signs of interval and frequency contrasts.')
    note('Keine vorab gelernte KI; Referenzspuren werden je Fenster bereitgestellt. Testparameter sind Sensitivitätsannahmen, keine gemessenen GNSS-Spezifikationen.','No trained AI; reference records are supplied for each window. Parameters are sensitivity assumptions, not measured GNSS specifications.')
    br()
    h('3. Versuch v0.1.0 – Ergebnisse','3. Experiment v0.1.0 – results')
    s('3.1 Relative Bewegung ohne Referenzatlas','3.1 Relative motion without a reference atlas')
    data=[ [p('Störung','Perturbation'),p('Beobachtet','Observed'),p('Richtig','Correct'),p('Offen','Unresolved'),p('Neu / weg','New / lost')] ]
    for sc,name in zip(('ideal','moderate','stress'),('Ideal',p('Moderat','Moderate'),p('Stark','Stress'))):
        x=route['totals'][sc]; y=route['handover_counts'][sc]
        data.append([name,x['observations'],x['correct'],x['open_or_conflict'],f"{y['new']} / {y['lost']}"])
    t(data,[118,92,88,88,cw-386])
    note('434 von 437 relativen Quellenbeobachtungen richtig; drei offen; keine falsche eindeutige Bewegungszuordnung in diesem synthetischen Verlauf. Die beiden ausgewerteten Merkmale sind durch dieselbe Generatorbewegung gekoppelt.','434 of 437 relative source observations correct; three unresolved; no wrong definite motion classification in this synthetic route. Both evaluated features are coupled through the same generator motion.')
    s('3.2 Referenzort-Zuordnung (1.296 Abfragen, 7.776 Bewertungen)','3.2 Reference-site recognition (1,296 queries, 7,776 evaluations)')
    story.append(chart(de));note('Abb. 1. Korrekte und eindeutige Zuordnungen von je 36 Versuchen an Referenzorten. Die Werte werden aus den archivierten JSON-Daten gezeichnet.','Fig. 1. Correct and unique classifications out of 36 trials at reference sites per scenario. Drawn from the archived JSON results.')
    add('Bei moderater Störung und 10 km Abstand waren 33/36 Zuordnungen richtig und eindeutig; bei 1 km 8/36, bei 1 m keine. Im 1-m-Szenario waren sogar alle 32 eindeutigen Antworten falsch. Ohne Referenzort (zwischen dem Raster) waren bei 10 km Abstand nur 17/36 nächstgelegene Orte eindeutig richtig. Die Methode ermittelt keine kontinuierliche Position.','With moderate perturbations and 10 km spacing, 33/36 were correct and unique; with 1 km, 8/36; with 1 m, none. At 1 m, all 32 definite classifications were wrong. Between grid sites at 10 km spacing, only 17/36 nearest sites were correct and unique. The method does not compute a continuous position.')
    add('Die Frequenzvariante allein war bei 1 km (13/36) besser als die Gesamtfusion (8/36). Die einfache Zählkontrolle liefert dieselben Rangfolgen wie der plektative Kern. Sechs implementierte Prüfungen bestanden; ein zusätzlicher Genauigkeitsvorteil der Algebra ist nicht belegt.','Frequency-only matching scored higher at 1 km (13/36) than full fusion (8/36). The plain-count control yields the same rankings as the plectative core. Six implemented tests passed; an incremental accuracy benefit of the algebra is not established.')
    br()
    h('4. Versuch v0.2.0 – lokaler Nullpunkt','4. Experiment v0.2.0 – local origin')
    add('Nach dem Einwand der Autorin wird die geometrische Testwelt entfernt. Der Empfänger führt (0,0,0) als Kennung seines lokalen Standpunkts; das ist weder eine Weltkoordinate noch eine numerische Raumrechnung. Einzige Daten sind opake Ereignis-IDs, eigene lokale Zähler, symbolische Frequenz-/Pegelbänder und lokale Empfangsbestätigungen. Das Testalphabet erzeugt engeren, gleichbleibenden oder weiteren Empfangstakt und passende Frequenz-/Pegelzeichen. Es ist eine vorgegebene Symbolregel, kein Modell elektromagnetischer Wellen. [16]','Following the author’s objection, the geometric test world is removed. The receiver uses (0,0,0) as the label of its local standpoint, not a world coordinate or numeric spatial calculation. Inputs are opaque event IDs, independent local counters, symbolic frequency/level bands and local reception confirmations. The alphabet supplies shorter, unchanged or longer receive intervals and corresponding frequency/level signs. This is a predefined symbolic rule, not an electromagnetic wave model. [16]')
    add('Zwei von drei übereinstimmenden Merkmalen bestimmen eine relative Quellenrelation. Die plektative Addition hält die Herkunft der zugehörigen Beobachtungen getrennt. Jeweils drei Quellen werden in 160 lokalen Empfängerfenstern pro Störszenario verarbeitet (Seed 421). Senderwechsel erhalten eine neue Quellenkennung; das Fenster ist eine lokale Auswerteaktion, keine globale Gleichzeitigkeit.','Two of three matching features determine a relative source relation. Plectative addition retains the provenance of the corresponding observations. Three sources per receiver-local window are processed in 160 windows per perturbation scenario (seed 421). A transmitter change receives a new source ID; a window is a local inference action, not global simultaneity.')
    s('4.1 Resultate – 800 Fenster, 2.400 Relationen, 513 Quellenwechsel','4.1 Results – 800 windows, 2,400 relations, 513 source changes')
    rows=[[p('Szenario','Scenario'),p('Richtig','Correct'),p('Falsch','Wrong'),p('Offen','Unresolved')]]
    for key,label in [('ideal','Ideal'),('einzelfehler',p('Einzelfehler','Single-feature error')),('taktabweichung',p('Taktabweichung','Interval distortion')),('ausfall',p('Fehlender Endmarker','Missing end marker')),('korreliert',p('Korrelierter Fehler','Correlated fault'))]:
        x=data2['results'][key];rows.append([label,x.get('correct',0),x.get('wrong',0),x.get('unresolved',0)])
    rows.append([p('Gesamt','Total'),2140,146,114]);t(rows,[cw-261,87,87,87])
    add('Die fünf automatischen Prüfgruppen bestätigen den konstanten Nullpunkt, Invarianz gegen Verschiebung lokaler Uhrursprünge und Paketordnung, Behandlung identischer bzw. widersprüchlicher Duplikate sowie das Offenlassen fehlender Daten und metrischer Werte. Zwei korrelierte fehlerhafte Merkmale können den Mehrheitsentscheid täuschen. Die Zahlen prüfen die Robustheit des Symbolprotokolls; sie messen keine realen Funk- oder Raumverhältnisse.','The five automated check groups confirm a constant origin, invariance to shifts of local clock origins and packet order, handling identical or contradictory duplicates, and leaving missing data and metric values unresolved. Two correlated wrong features can defeat the majority decision. The numbers test symbolic protocol robustness, not real radio or spatial conditions.')
    story.append(box(p('<b>Identifizierbarkeit:</b> Der Generator legt keine quantitative Abbildung von Fahrzeuggeschwindigkeit/Höhe auf Marker fest. Gleiche Symbolspuren lassen daher mehrere hypothetische metrische Zustände zu. Der Kern meldet beide Werte als nicht identifizierbar.','<b>Identifiability:</b> The generator defines no quantitative mapping from vehicle speed/altitude to markers. The same symbolic trace therefore permits several hypothetical metric states. The core leaves both values unidentified.')))
    br()
    h('5. Diskussion und Reproduzierbarkeit','5. Discussion and reproducibility')
    s('5.1 Vergleichsforschung','5.1 Comparison with prior research')
    add('STAN schätzt Satelliten- und Fahrzeugzustände u. a. aus Dopplerbeobachtungen [7–8]. Die Starlink-Studie meldet 2 m 3D-Positionsfehler bei 20 s realer Signalbeobachtung [9]. Kepler und OpSTAR untersuchen optische Inter-Satelliten-Verbindungen; der Kepler-Laboraufbau erreichte etwa 100 µm bei Pseudostreckenmessung, aber mit gemeinsamer Zeitreferenz [10, 15]. BeiDou und verteilte Uhrenhaltung zielen ebenfalls auf autonome Konstellationen mit koordinierter Systemzeit [11–12]. Uhrenoffset und Drift bleiben unterschiedliche Messfehler [13]. GRACE-FO demonstriert Nanometerauflösung bei relativen Laser-Abstandsänderungen, keine nanometergenaue Fahrzeugposition [14].','STAN estimates satellite and vehicle states in part from Doppler observations [7–8]. The Starlink study reports 2 m three-dimensional position error in 20 s of real signal observation [9]. Kepler and OpSTAR investigate optical inter-satellite links; the Kepler laboratory achieved roughly 100 µm pseudorange accuracy, with a common time reference [10, 15]. BeiDou and joint timekeeping similarly pursue autonomous constellations with coordinated system time [11–12]. Clock offset and drift remain distinct measurement errors [13]. GRACE-FO demonstrates nanometre resolution in relative laser range changes, not nanometre vehicle positioning [14].')
    s('5.2 Grenzen und nächste Schritte','5.2 Limits and next steps')
    add('Die beiden Prototypen prüfen alternative Informationsverarbeitung, aber weder einen Widerspruch zu physikalischen Theorien noch die Ablösung von globaler GNSS-Kalibrierung. Die tatsächliche Positions-, Höhen- und Geschwindigkeitsbestimmung erfordert nachvollziehbare physikalische Messbeziehungen, eine unabhängige Validierung und gegebenenfalls eine räumliche Verankerung. Der folgende Messdatenversuch soll lokale Rohsignale, Frequenz/Phase, Uhrdrift, Signalstörung und unabhängig gemessene Fahrzeugbewegung vergleichen, ohne dem Kern eine globale Uhr vorzugeben.','Both prototypes test alternative information processing, but neither a contradiction of physical theories nor a replacement for global GNSS calibration. Actual position, altitude and speed estimation require traceable physical measurement relations, independent validation and possibly spatial anchoring. The next measurement experiment should compare local raw signals, frequency/phase, clock drift, signal disturbance and independently measured vehicle motion without supplying a global clock to the core.')
    s('5.3 Reproduktion und Verfügbarkeit','5.3 Reproduction and availability')
    note('Python 3.10+; Standardbibliothek; matplotlib nur für optionale Grafik. Im GitHub-Projekt [16]:','Python 3.10+; standard library; matplotlib for the optional figure only. In GitHub project [16]:')
    for line in ['cd experiments/v0.1.0','python test_navigation.py','python route_test.py','python plot_results.py  # optional','cd ../v0.2.0','python Plektativ_RGB_Lokaler_Nullpunkt.py']:
        add(line,st='mono')
    add('Die Rohdaten, CSV/JSON-Ausgaben, Methodenberichte, Fehlerfälle, Chronologie und PORL-Originalfassung [5] sind im Repository zugänglich. Fremde Quellen behalten ihre Rechte. Kein neues DOI und kein Peer-Review.','Raw data, CSV/JSON outputs, method reports, failure cases, chronology and the original PORL licence [5] are available in the repository. External sources retain their rights. No new DOI or peer review.')
    br()
    h('Literatur und Quellen','References and sources')
    note('Nummerierte Quellen für beide Sprachfassungen. [1–6] Forschungsgrundlagen und Rechenregeln; [7–15] Vergleichsforschung; [16] Quellcode und Testdaten.','Numbered references for both language versions. [1–6] research foundations and arithmetic; [7–15] related research; [16] project source and test data.')
    for i,ref in enumerate(refs[:8],1):
        add(f'[{i:02d}] '+ref,st='ref')
    note('Die lokale Arbeit [2] ist noch nicht separat veröffentlicht; der GitHub-Link ist absichtlich die alleinige Fundstelle. Die DOI von TdR, Tensor-Sim und PORL stammen aus der von der Urheberin am 17.12.2026 vorgelegten Publikationsübersicht.','The local manuscript [2] has not been separately published; its GitHub link is intentionally the sole reference. The TdR, Tensor-Sim and PORL DOIs were supplied by the author on 17 December 2026.')
    br()
    h('Literatur und Quellen (Fortsetzung)','References and sources (continued)')
    for i,ref in enumerate(refs[8:],9):add(f'[{i:02d}] '+ref,st='ref')
    s('Quellenhinweis','Source note')
    add('Die Vergleichsrecherche umfasste zugängliche Texte, Abstracts und Projektbeschreibungen. Nicht frei verfügbare Volltexte wurden nicht beschafft. Die Literatur begründet keine abschließende Neuheitsprüfung und bestätigt nicht die behauptete Nanometerhypothese.','The comparison used accessible texts, abstracts and project descriptions. Restricted full texts were not obtained. The literature is not a conclusive novelty assessment and does not validate the proposed nanometre hypothesis.')
    note('Zitiervorschlag: Pulvermacher, D. R.-K. (2026). Plektative RGB-Satellitennavigation. Working Paper v0.2.0, 17.12.2026. GitHub.','Suggested citation: Pulvermacher, D. R.-K. (2026). Plectative RGB Satellite Navigation. Working Paper v0.2.0, 17 December 2026. GitHub.')
    path=OUT/('Plektative_RGB_Satellitennavigation_Working_Paper_DE.pdf' if de else 'Plectative_RGB_Satellite_Navigation_Working_Paper_EN.pdf')
    doc=SimpleDocTemplate(str(path),pagesize=A4,leftMargin=margin,rightMargin=margin,topMargin=55,bottomMargin=48,title=p('Plektative RGB-Satellitennavigation','Plectative RGB Satellite Navigation'),author='Destiny Rai-Ko Pulvermacher')
    def footer(canvas,doc):
        canvas.saveState()
        if doc.page>1:
            canvas.setFont('Sans',8);canvas.setFillColor(M);canvas.drawString(margin,H-27,'PLECTATIVE RGB / TdR');canvas.drawRightString(W-margin,H-27,'WORKING PAPER · v0.2.0 · '+lang);canvas.setStrokeColor(L);canvas.line(margin,H-35,W-margin,H-35)
        canvas.setStrokeColor(L);canvas.line(margin,35,W-margin,35);canvas.setFillColor(M);canvas.setFont('Sans',7.9);canvas.drawString(margin,22,'Destiny Rai-Ko Pulvermacher · PORL v1.0 · 17.12.2026');canvas.drawRightString(W-margin,22,str(doc.page));canvas.restoreState()
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print(path)
if __name__=='__main__':build(True);build(False)
