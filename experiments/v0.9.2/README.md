# v0.9.2 – Aktive Kartenfortschreibungskorrektur aus lokalen Markervergleichen
**18.12.2026 · Forschungskonzept: Destiny Rai-Ko Pulvermacher · PORL v1.0**

## Aufgabe

Die Urheberin beanstandete nachvollziehbar, dass v0.9.1 zwar die tatsächlichen nativen TensorSim-Phasen beobachtete, aber noch keine aktive Korrektur der Fahrzeugfortschreibung durchführte. Sie bat um Implementierung ohne eigenmächtige physikalische Interpretation. Dieses Experiment aktiviert die Korrektur als rein algorithmische, empirisch kalibrierte Vergleichsfunktion und trennt sie vom Beweis einer physikalischen Messbeziehung.

## Tatsächliche Schnittstelle

- Original-TensorSim 1.17 wird mit geprüfter Originaldatei (gleicher SHA-256 wie v0.9.1) und Standardkonfiguration live ausgeführt: 241 Schalen, 3.133 Knoten, 129.600 Ticks pro Umdrehung.
- Unveränderte v0.8-Software (lokale Uhren, gewöhnliche Doppelmarker, asynchroner plektativer RGB-Quellenverlauf, additive Prim-Bündelung, Fibonacci-Signalpfadannahme, lokale Nullposition und Kartenlänge/Fahrzeuglogik) plus unveränderte LiveTensor-Schnittstelle aus v0.9.1.
- Kein neuer physikalischer Phase-zu-Meter-, Phase-zu-Hertz- oder Laufzeitansatz, keine Lorentz-Transformation, keine Winkel, keine globale Uhr als Empfängerinput. Der v0.8-Kanal selbst enthält weiterhin die früher offen gelegte symbolische Annahme der auf ganze Meter pro Takt quantisierten Bewegungspfadänderung; das ist keine gemessene reale Funkwirkung.
- **Zusätzlicher ausdrücklich algorithmischer Kalibrierungsschritt:** in einer vom Test unabhängigen simulierten Vermessung werden 16 Geschwindigkeitsbänder von 0 bis 15.999 mm pro lokalem Fahrzeugtakt durch je zwei bekannte Sensorstandards (unteres/oberes Ende eines 1.000-mm-Bandes) erfasst. 32 Kalibrierungsströme über 650 Softwareereignisse, jeweils 12 Sendereignisse; insgesamt 249.600 Kalibrierungsmarker. Der Original-TensorSim läuft hierbei mit; die wiederholbaren nativen Phasenpaare werden als binäre Identitätsfingerabdrücke verwendet, nicht in Weg, Geschwindigkeit oder physikalische Zeit umgerechnet. Es ist eine gemeinsame reproduzierbare **Software-Zustandsreferenz**, keine nachgewiesene physikalisch beobachtbare lokale Zeitreferenz. Die Kalibrierung erhält externe bekannte Geschwindigkeitsstandards; die Live-Auswertung erhält keine wahre Geschwindigkeit, tatsächliche Kartenposition oder versteckten Fahrbefehl als Lösung.
- **[active_trial.py](active_trial.py):** Aus dem unveränderten v0.8-Doppelmarker wird die beobachtete Differenz der Sende- und Empfangsintervalle übernommen. Nur direkt aufeinanderfolgende empfangene Quellenmarker werden verglichen. Mindestens sechs Quellen und alle RGB-Kanäle müssen vorhanden sein. Zu jedem nativen Paar wird eine empirische Tabelle abgerufen; jeder Kandidat muss alle vorhandenen Quellenbeobachtungen erklären. Additive Quellenprovenienz. Bei unbekannter Phase/Mehrdeutigkeit oder nichtpassenden Daten bleibt der unabhängige Geschwindigkeitswert unverändert. Bei einer passenden zusammenhängenden Menge kalibrierter Geschwindigkeitsbänder wird der tatsächlich gemeldete Sensorwert nur dann berichtigt, wenn er außerhalb des beobachteten Bandes liegt. Es wird kein beliebiger Punktwert im Band als wahre Geschwindigkeit angenommen. **Der korrigierte Sensorwert wird unmittelbar an den unveränderten additiven Kartenfortschrittsregler übergeben.** Ein zweiter Empfänger erhält auf derselben Fahrt die unberichtigte Sensormeldung.
- Eigenständige Vergleichsläufe: Korrektur aus, native Phasenreferenz eingefroren, vollständiger Satellitenausfall, falscher Ausgangspunkt, andere Uhrenrate, realistische nicht auf die Kalibrierungsuntergrenzen fallende (fractional) symbolische Geschwindigkeitswerte, Phase-blinde Kalibrierung mit denselben Beobachtungen ohne Phase-Index. Die Phase-blinde Kontrolle prüft explizit, ob TensorSim gegenüber den ohnehin bestehenden Uhrinformationen einen eigenen Vorteil liefert.

## Ergebnis

Vorgegebene Route 5.222,582 m, 16 Testfahrten und 78.144 empfangene mobile Testmarker (zusätzlich zu den separaten Kalibrierdaten). 1.448 aktive Korrekturen über alle Vergleichsvarianten. Vorzeichen der Zielabweichung: negativ davor, positiv dahinter. Auswertungskriterien sind von der Modellwahrheit getrennt.

| Test | Zielabweichung | Zahl aktiver Korrekturen |
|---|---:|---:|
| Ideal mit Phasen-Kalibrierung | 0,000 m | 0 |
| Moderat mit Phasen-Kalibrierung | −14,053 m | 142 |
| +1 % ohne Korrektur | −52,382 m | 0 |
| +1 % mit Phasen-Kalibrierung | −52,382 m | 0 |
| −1 % ohne Korrektur | +52,417 m | 0 |
| −1 % mit Phasen-Kalibrierung | +0,280 m | 435 |
| −1 % Phase-blind | +0,280 m | 435 |
| −1 % eingefrorene unbekannte Phasenreferenz | +52,417 m | 0 |
| −1 % vollständiger Satellitenausfall | +52,417 m | 0 |
| +1 % Geschwindigkeiten im Bandinnern | −52,099 m | 0 |
| −1 % Geschwindigkeiten im Bandinnern | +52,169 m | 1 |
| −1 % Geschwindigkeiten im Bandinnern, ohne Korrektur | +52,195 m | 0 |
| Falscher Anfangsanker | +150,000 m | 0 |
| Stillstand | kein Ziel; 0 m Bewegung | 0 |
| Abweichende Sender-Uhrenraten zur Kalibrierung | +52,417 m | 0 |
| −1 % mit Original-Kegelaktivierung | +0,280 m | 435 |

Ohne Korrektur betrug der moderate Fehler −10,936 m (v0.8/v0.9.1, gleicher Regler und gleiche Testparameter). Die neue Korrektur kann Rauschfehler einseitig begrenzen und dadurch den Gesamtfehler sogar verschlechtern. Der gute Wert bei −1 % ist bedingt durch die Lage der Testgeschwindigkeiten nahe an den unteren Grenzen der kalibrierten Bänder; Geschwindigkeiten im Bandinnern zeigen keine nennenswerte Verbesserung. Die aktive Korrektur ist nachweislich in die Fortschreibung eingebunden, nicht bloß beobachtet: 435 Änderungen im −1%-Hauptlauf. Der Phase-blinde Kontrollversuch liefert exakt das gleiche Ergebnis. **Ein spezifischer Nutzen der TensorSim-Phasen zur Genauigkeitsverbesserung ist damit nicht nachgewiesen.** Die native Phasenreferenz dient hier als Datensatzschlüssel für die Vergleichskalibrierung, nicht als neue Wegeinformation. Keine realen GPS-Funkdaten.

## Identifizierbarkeitskontrolle

Der unveränderte v0.8-Signalgenerator erzeugt in 40 Taktgruppen mit 12 Quellen identische vollständige 480 Marker für tatsächliche Wegschritte von 8.000 und 8.999 mm. Bei gleicher nativer TensorSim-Schrittabfolge sind auch die Phasenwerte unverändert zwischen diesen zwei Szenarien. Deshalb gibt es keine eindeutige Sub-Band-Geschwindigkeitsbestimmung aus diesen simulierten Informationen. Die 0,280 m Zielabweichung einer Fahrt belegt insbesondere keine allgemeine satellitengestützte Submeter-Ortung.

## Reproduktion und Rohdaten

Python 3.10+ mit numpy, pandas, matplotlib:
```bash
python active_trial.py /pfad/zur/originalen/TensorSim-Datei.py
```
Originaldatei wird wie v0.9.1 SHA-geprüft und bleibt unverändert. [Ergebnisse](results/Ergebnisse.json), [Laufprotokoll](results/run.log), [Rohdaten](results/). Die Live-Fahrtdatensätze enthalten korrigierte Sensormeldung, unabhängige Sensorfortschreibung und getrennte, ausschließlich zur Bewertung bestimmte Wahrheitswerte. Markerdateien enthalten die tatsächlich empfangenen lokalen Marker, deren Decodierung und native Phasenbeobachtung. Die komplette rohe Kalibrierungsuhr-Arraystruktur, die gemessenen Kalibrierungsstandards, die Quellenreihenfolge und die Teilarchive sind in [calibration_metadata.json](results/calibration_metadata.json) beschrieben. Die rohen Kalibrierungszeitwerte sind int64; die nativen initialen Knoten und pro Schale unmodulierten Drifts/Phasenstöße sind separat archiviert. Per-Quelle Fibonacci-Prefixlängen und gemeinsame Event-Identitäten bewahren die übrigen Kalibrierungsmarkerfelder. Alle Kalibrierungsuhrwerte wurden bei unabhängiger Wiederholung auf exakte Gleichheit geprüft. Die Phasenrohdaten für die v0.9.1-Grundintegration sind ebenfalls in der vorherigen Version dokumentiert. Die Testfahrt-Phasen werden aus der LiveTensor-Dynamik erzeugt; für den Standardprofilempfänger dienen die selben deterministisch erzeugten Phasepaare als Referenz. 

**Forschungsstand:** Bedingte aktive Fehlerkorrektur auf Basis der bestehenden lokalen Symbolmarker und separat trainierten Vergleiche. Keine physikalische TdR-Phase-zu-Funkmessbeziehung implementiert oder belegt, kein allgemein zuverlässiger Positionsregler und keine unabhängige absolute Ortsbestimmung. Native Phaseninformation wird verarbeitet, bringt jedoch unter diesen Tests keinen nachgewiesenen Zusatzvorteil gegenüber der Phase-blind-Variante. 

## English summary

An active correction is implemented on top of unmodified v0.8 symbolic marker signals and the live original TensorSim standard configuration. Separate calibration runs record source-local clock signatures at independent speed-standard endpoints. Native TensorSim phase identities index the empirical records; there is no invented phase-to-distance, Hertz or time law. A conservative band constraint is actively applied to the reported vehicle sensor, not hidden true displacement. In one −1% sensor-bias drive the destination error decreases from 52.417 m to 0.280 m, but a phase-blind control produces exactly the same result, overestimation is not corrected, and moderate-noise error worsens. Different true displacements can yield identical ordinary markers and native phases. This is a conditional symbolic-model experiment, not evidence of physical navigation or nanometre accuracy.

## Forschungsgrundlagen / Research lineage
- [Tensor der Realitäten, DOI 10.5281/zenodo.18727529](https://doi.org/10.5281/zenodo.18727529)
- [Tensor-Sim v1.17.1, DOI 10.5281/zenodo.18301082](https://doi.org/10.5281/zenodo.18301082) (related published work; exact input file in trial uses internal v1.17 and a verified SHA-256).
- [Lokale Struktur von Raum, Gravitation, Zeit und Materie](https://github.com/RaikoPulvermacher/Lokale-Struktur-Raum-Gravitation-Zeit-Materie), unveröffentlichtes Manuskript, 16.12.2026, E.2–E.7 (Doppelmarker und lokale Aufzeichnung).
- [Plectative RGB Spatial Reconstruction](https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction)
- [Vergleichsarbeiten und Referenzen](../../research/Wissenschaftliche_Referenzen.md)
