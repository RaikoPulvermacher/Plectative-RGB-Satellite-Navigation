# v0.7.0 – Lokaler Uhrenvergleich, Doppler und TdR-Dichtefolge
**18.12.2026 · Forschungskonzept: Destiny Rai-Ko Pulvermacher · PORL v1.0**

## Forschungsfrage
Die Urheberin führte den Ansatz auf einen Uhrenvergleich zurück: Satelliten existieren als jeweils eine äußere Einheit, jeder Sender hat seine eigene lokale Uhr, der Empfänger ebenfalls. Die lokale Nullposition bleibt (0,0,0). Frequenzänderungen und mehrere Quellen sollen ohne Winkel, Ephemeriden, globale Zeit oder Kartenposition im Empfänger ausgewertet werden. Die Fibonacci-Folge beschreibt in ihrer Hypothese die durchlaufenen Raumdichten; die äußere Quellenexistenz und die Prim-Bündelung organisieren den Empfang. Die Eins bleibt anfängliche Einheit, nicht klassische Primzahl.

## Trennung des Versuchs
- **Empfänger ([local_receiver.py](local_receiver.py)):** fortlaufende Marker pro Quelle, unabhängige lokale Zeitmarken, Vergleich der Abstände zweier empfangener Ereignisse derselben Quelle, Frequenzdifferenz, additive plektative RGB-Quellenrelationen und Prim-Bündelung (1,1,2,3,5,7,...). Fehlende direkte Vorgängermarker bleiben gekennzeichnet; der Vergleich kann zwischen den tatsächlich empfangenen Endpunkten erfolgen. Kein Zugriff auf Weltzeit, Winkel, Bahnen, Karte oder tatsächliche Entfernungen. Kein Mehrheitsentscheid. Die nominalen Takteinheiten sind vorgegeben; die Unterschiede der Taktraten werden nicht korrigiert.
- **Generator/Evaluator ([clock_trial.py](clock_trial.py)):** wiederverwendeter synthetischer kinematischer Kanal, 24 Quellen, neun sichtbar, vorausbestimmte 5.222,582-m-Kartenroute Rathaus Bad Brückenau–Oberleichtersbach; 388,968 s. Klassische Geometrie, Doppler und Lichtgeschwindigkeit ausschließlich zur Erzeugung und metrischen Auswertung von Vergleichsdaten. Die simulierten Marker sind Abtastungen eines kontinuierlichen Signalmodells, keine realen Funkmessungen. Die Fahrzeugfahrt wird nicht gesteuert.
- **Hypothetischer Dichtekanal:** separate Zusatzbeobachtung. Es wurde *nicht* angenommen, dass die Fibonacci-Stufen bereits messbar aus realem GPS-RF decodiert werden können. Als ausdrücklich vom Implementierer gewählte Prüfabbildung setzt eine Schichtbreite von 100 km ein; weitere Breiten folgen der Fibonacci-Rekursion. Der Generator erzeugt die geordnete Stufenfolge entlang der modellierten Entfernung. Der Empfänger verwendet nur diese Folge und die gemeinsam vorgegebene Kalibrierung, um ein Entfernungsintervall zu bestimmen. Das ist eine zusätzlich eingespeiste, von der Wahrheit abhängige Information, kein Nachweis einer physikalischen TdR-Abbildung.

## Ergebnisse
| Szenario | Empfangene Marker | Richtige gemeinsame Relationen | Mittlerer abs. Fehler der Entfernungsänderung (m) | Mittlerer abs. Doppler-Radialratenfehler (m/s) |
|---|---:|---:|---:|---:|
| Ideal | 1719 | 1710/1710 | 0,1003 | 0,0000480 |
| Moderat | 1664 | 1655/1655 | 1,2577 | 0,03793 |
| Stark | 1499 | 1490/1490 | 18,6208 | 0,45440 |
| Halt-Kontrolle | 1677 | 1668/1668 | 1,3403 | 0,04087 |

6.559 empfangene Marker; 6.523 von 6.523 auswertbaren Paare korrekt in dieser Testwelt. Die ersten neun Marker pro Lauf haben kein vorher empfangenes Ereignis derselben Quelle. 287 unterbrochene direkte Vorgängerketten insgesamt; alle im Journal rekonstruierbaren Empfangsreihenfolgen vollständig erhalten, verlorene Ereignisse nicht wiedergewonnen. Die Signale der modellierten Quellen weisen in diesem Versuchsaufbau deutliche radiale Bewegungen auf, auch beim Halt. Es handelt sich nicht um 6.523 unabhängige statistische Validierungen oder tatsächliche Funkdaten. Die mittleren Fehler beschreiben die Änderung der Quelle-Empfänger-Entfernung pro empfangenem Paar, nicht den Positionsfehler des Fahrzeugs. Metrische Größen werden nur vom Evaluator aus Markerticks und Frequenzen unter Verwendung nomineller Lichtgeschwindigkeit und Trägerfrequenz berechnet.

Die absolute Entfernung ist nicht allein durch den Uhrenvergleich identifiziert: feste unabhängige Uhrenursprünge fallen beim Differenzvergleich heraus, unterschiedliche Taktraten jedoch nicht. Als gesonderte Kontrolle wurde pro Quelle die erste wahre Entfernung als externer Anker hinzugefügt. Der mittlere absolute Folgefehler war ideal 0,0992 m; moderat 70,26 m; stark 1.223,40 m; Halt 83,04 m. Dieser Anker war **kein** Eingang des Empfängers. Der Dopplerwert ist eine radiale Relativgeschwindigkeit, nicht die absolute Geschwindigkeit des Autos.

Der hypothetische Dichtekanal enthielt die wahre Entfernung in 6.559/6.559 Intervallen, **konstruktionsbedingt**, bei grober Bandbreite 8,9–14,4 Millionen Meter. Je Lauf änderte sich eine Stufenfolge. Das ist kein unabhängiger Erfolg der physikalischen Hypothese, keine absolute Präzisionsmessung. Das Fehlen dieser Zusatzinformation verändert die Vergleiche der Uhren- und Frequenzmarker nicht. Eine andere physikalisch definierte Dichte-Messbeziehung wäre separat zu testen.

## Mehrdeutigkeitskontrollen
1. 24 Quellen, je 40 Marker: zwei synthetische Welten mit gemeinsam verschobenen Quell- und Empfängertrajektorien erzeugen exakt dieselben 960 vollständigen Marker einschließlich Frequenzen und hypothetischen Dichtefolgen. Absolute Fahrzeuggeschwindigkeit ist im Generator 0 bzw. 15 m/s. Beide Welten erhalten identische Empfängerausgaben. Dieser Test gilt für die unbeschränkte, vereinfachte relative Testwelt; beide Trajektoriensätze werden nicht als physikalisch gültige GPS-Orbits behauptet.
2. Gleiche lokale Einzelquellen-Zeitmarker bei 1 ms zusätzlicher Laufzeit und kompensiertem Uhrenursprung, konstante Änderung der absoluten Entfernung um 299.792,458 m; bei unveränderter relativer Bewegung gleiche Dopplerinformation. Diese Kontrolle betrifft die unmarkierte Einweg-Laufzeit, nicht einen unabhängig kalibrierten Dichtekanal.
3. Zwei Abstände von 22.000.000 m und 22.000.001 m erzeugen im künstlichen Dichtekanal dieselbe vollständige Fibonacci-Stufenfolge.

## Reproduktion
Python 3.10+, Standardbibliothek:
```bash
python clock_trial.py
```
[Ergebnisse](results/Ergebnisse.json) · [Laufprotokoll](results/run.log) · Rohdaten ([ideal](results/Marker_ideal.jsonl.gz), [moderat](results/Marker_moderate.jsonl.gz), [stark](results/Marker_stress.jsonl.gz), [Halt](results/Marker_halt_control.jsonl.gz)). Die mitgelieferten älteren Moduldateien sind unverändert wiederverwendete Abhängigkeiten; v0.7 startet ausschließlich mit clock_trial.py.

**Stand:** Das lokale Protokoll verarbeitet mehrere Quellen und erkennt in diesem Szenario relative Entfernungsänderungen. Absolute Fahrzeuggeschwindigkeit, Höhe, Kartenposition, Navigation zum Ziel und Nanometergenauigkeit wurden nicht bestimmt. Weder ART noch SRT oder Newtonsche Bahndynamik werden im Empfänger ausgewertet; dies belegt nicht deren physikalische Entbehrlichkeit. Die Fibonacci-Dichtehypothese benötigt als nächsten Schritt eine konkrete unabhängig messbare Signalgröße mit einer vorab spezifizierten Dichte-Laufzeit-/Entfernungsbeziehung.

## English summary
This receiver-local clock-comparison trial processes successive independent local clock records and Doppler observations, retaining source identity through additive plectative RGB and prime-sized bundles. It runs on the previously mapped 5.22 km route using synthetic RF observations; neither absolute time nor ephemerides, angles or map positions are receiver inputs. 6,523/6,523 evaluable relative range-change signs were correct under the four specified scenarios, including stationary control. Absolute vehicle velocity and position remain unidentified. An artificial Fibonacci layer calibration was tested separately as a hypothetical **additional** observed channel, with containment by construction and coarse 8.9–14.4 million metre intervals. Two unconstrained synthetic worlds with differing vehicle speeds yield identical full observations and receiver outputs. This is a conditional model test, not a demonstration of physical TdR laws or real GPS positioning.

## Forschungsgrundlagen / Research lineage
- [Tensor der Realitäten, DOI 10.5281/zenodo.18727529](https://doi.org/10.5281/zenodo.18727529)
- [Lokale Struktur von Raum, Gravitation, Zeit und Materie](https://github.com/RaikoPulvermacher/Lokale-Struktur-Raum-Gravitation-Zeit-Materie), unveröffentlichtes Manuskript, 16.12.2026, E.2–E.7 (Doppelmarker und lokale Aufzeichnung).
- [Plectative RGB Spatial Reconstruction](https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction)
- [Vergleichsarbeiten und Referenzen](../../research/Wissenschaftliche_Referenzen.md)
