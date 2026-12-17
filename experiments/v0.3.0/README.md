# v0.3.0 – Fahrversuch · Bad Brückenau – Oberleichtersbach
17.12.2026 · Forschungskonzept Destiny Rai-Ko Pulvermacher; Implementierung und Versuch mit KI-Unterstützung.
PORL v1.0 für den Originalcode, siehe LICENSE. Die Kartenroute stammt aus der verwendeten Kartenquelle; keine Rechte an fremden Kartendaten werden beansprucht.

## Aufbau
- Echte berechnete Straßenroute mit 5.222,582 m und 388,968 s; Fahrzeug mit konstanter Durchschnittsgeschwindigkeit (48,34 km/h) im Generator, keine echte Fahrt.
- Unveränderte plektative Auswertungskerne v0.1.0 und v0.2.0 aus https://github.com/RaikoPulvermacher/Plectative-RGB-Satellite-Navigation.
- 24 synthetische Satelliten, kinematische Bahnen und vereinfachte Distanz-/Dopplersignale aus v0.1.0; keine tatsächlichen GPS-Empfangsdaten. Generator verwendet relative Szenenzeit und Koordinaten; Empfänger erhält ausschließlich lokale Marker. Farben kennzeichnen Quellen.
- 41 Fenster je Störung, zwei Ereignisse je Quelle, lokale unabhängig gesetzte Uhren. v0.2 quantisiert die empfangenen Frequenz- und Spektralwerte; Wahrheit wird ausschließlich extern geprüft.
- Für den Zusatztest zur Ortung werden unabhängige synthetische Referenzempfänger an 53 Orten derselben Route (Abstand ca. 100,43 m) erzeugt. Diese vergleichen dieselben Broadcast-Ereignisse und haben denselben vorausgesetzten Geschwindigkeitsbetrag entlang der Route. Dies ist ein günstiger, nicht in der Praxis belegter Referenzatlas, keine reine Ortung ohne Zusatzinformation.
- Der qualitative v0.2-Atlasadapter zählt übereinstimmende Quellenrelationen ohne Ortsdaten. Vergleich mit dem unveränderten quantitativen v0.1-Atlas-Kern. Ein stationärer Empfänger am Start ist Negativkontrolle.
- Der Generator fährt die vorgegebene Kartenroute ab; dies ist keine geschlossene Regelung und keine autonome Navigation.

## Ergebnisse
| Szenario | v0.2 richtig / falsch / offen | v0.2 eindeutige Positionen (von 41) | v0.1 nächste Referenz korrekt und eindeutig (von 41) | v0.1 mittlerer Fehler bei eindeutiger Entscheidung |
|---|---:|---:|---:|---:|
| Ideal | 362 / 0 / 0 | 0 | 17 | 298,433 m |
| Moderat | 337 / 0 / 25 | 0 | 6 | 439,041 m |
| Stark | 252 / 0 / 110 | 0 | 1 | 1.692,022 m |

Am Ende wurde im v0.1-Zusatzversuch bei idealen und moderaten Bedingungen die Zielreferenz ausgewählt. Unter starken Störungen wurde eine Referenz nahe dem Start ausgewählt (5.021,713 m Rückstand). Bei v0.2 war das Ziel in keinem Szenario eindeutig feststellbar. Der stationäre Negativtest zeigt außerdem, dass der Zusatzatlas bei falscher Geschwindigkeitsannahme falsche Positionen anzeigen kann. Keine zuverlässige absolute Ortung und keine nachgewiesene Nanometergenauigkeit.

## Reproduktion
Python 3.10+; keine Drittbibliotheken für den Versuch. Optional matplotlib für die Grafik.
```bash
python road_trial.py
python plot_road.py
```
route.json enthält die berechnete Linie (Längengrad, Breitengrad) und Metadaten.
results/Ergebnisse.json: aggregierte Zahlen, Endzustände und Referenzzuordnung.
results/Fahrt_Rohdaten.jsonl.gz: alle 123 Abfragefenster mit lokalen Markern, unabhängiger Wahrheit, Schätzungen und Negativkontrolle. Die Referenzmessungen werden deterministisch aus dem Quellcode reproduziert.
