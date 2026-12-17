# v0.6.0 – Straßenfahrt mit TdR-Fibonacci-Kodierung, Prim-Bündelung und plektativem Markerstream

**Forschungskonzept:** Destiny Rai-Ko Pulvermacher · 17.12.2026 · [PORL v1.0](LICENSE).
**Status:** Durchgeführter synthetischer Navigationsversuch, keine reale Funkmessung, keine zuverlässige GPS-Ortung.

Wiederholung der in [v0.3.0](../v0.3.0/README.md) archivierten Kartenroute (Rathaus Bad Brückenau–Oberleichtersbach, 5.222,582 m, 388,968 s Generatordauer). Quelle der realen Straßenlinie: zuvor berechnete Kartenroute (Mapbox, siehe route.json). Die Karte ist nur Teststrecke und externe Zielzuordnung.

## Aufbau und Annahmen

- Unveränderte v0.5.0-Architektur (Quelle als identifizierbare Einheit, erhaltende plektative RGB-Addition, lokale Zähler, fortlaufende Markerketten, Prim-Bündel). Der Empfänger bleibt bei (0,0,0); kein globaler Zeitstempel oder Weltort als Auswertungseingabe.
- Architekturerweiterung: Um tatsächliche Funkdaten nicht vorzutäuschen, erzeugt der separate Testgenerator vereinfachte kinematische 24-Satelliten-Bahnen, Sichtbarkeit, Laufzeit-, Frequenz- und Pegel-Proxys aus v0.1.0. Das virtuelle Fahrzeug fährt die reale Kartenlinie nach vorgegebener Generatorbewegung ab. Das ist keine autonome Steuerung. Jeder sichtbare Sender erzeugt versetzte, synthetische Marker ungefähr alle zwei Generatorsekunden – nicht periodische RF-Pulse. Durchgehende analoge Funkwelle wird nicht simuliert.
- Der neue experimentelle Adapter bildet empfangene lokale Messmerkmale auf vorzeichengetrennte Fibonacci-Größenstufen ab: jeweils die kleinste Fibonacci-Zahl oberhalb des Betrags des lokalen Merkmals. Die beobachteten Merkmale sind Laufzeitintervallkontrast, Frequenzkontrast, Pegel, Frequenztrend. Die Zuordnung ist eine Implementierungsentscheidung, **keine physikalisch hergeleitete oder gemessene Raumdichte**. Die unbekannte physikalische TdR-Abbildung von Dichte auf Funkmerkmale bleibt offen. Der Adapter benutzt übliche Ganzzahlvergleiche und Differenzen der lokalen Zähler. Die additive RGB-Fusion selbst multipliziert nicht, verwendet keine Orbitalgleichung und keine räumlichen Vektoren.
- Extrakalibrierung zur Kartenortung: 53 synthetische, unabhängig verrauschte Referenzempfänger an anonymen Straßenpunkten (Abstand ca. 100,43 m), jeweils mit demselben vorausgesetzten Bewegungsbetrag entlang der Route. Sie beobachten dieselben simulierten Broadcast-Marker. Die Auswertung erhält nur Referenzkennungen und Messsignaturen. Eine solche Referenzinfrastruktur ist nicht real vorhanden; die vorausgesetzte Geschwindigkeit ist ein günstiger, aber fehleranfälliger Zusatzmodellparameter.
- Alle Marker werden nacheinander in Empfangsreihenfolge verarbeitet. Fortlaufende Auswertung verwendet die jüngste Evidenz jeder Quelle innerhalb der 18 zuletzt empfangenen Marker (rollender lokaler Markerspeicher, keine gemeinsamen Zeitfenster). Referenz-Bündelkontrollen werten das letzte vollständig abgeschlossene Prim-, Fibonacci- oder feste Siebener-Bündel aus; diese können gegenüber fortlaufender Verarbeitung veralten. Konventionell quantisierte Messmerkmale dienen als numerische Kontrolle, nicht als heimlich verwendete Lokalisierung im neuen Pfad.
- 41 externe Ablesezeitpunkte je Durchlauf dienen ausschließlich zur Fehlerprüfung. Sie sind keine Abtastfenster des Empfängers. Stopptest: ein Empfänger bleibt am Start stehen, während die Referenzen Bewegungsannahmen behalten. Fehler sind Wegpositionsdifferenzen entlang der Route, keine 3D-Ortsfehler.

## Ergebnisse
| Bedingungen | Empfangene Marker | Unterschiedliche Quellen | Prim-Bündel |
|---|---:|---:|---:|
| Ideal | 1.719 | 9 | 50 |
| Moderate Störungen | 1.670 | 9 | 49 |
| Starke Störungen | 1.443 | 9 | 45 |
| Negativkontrolle: Halt | 1.665 | 9 | 49 |

Alle drei Bündelvarianten erhalten dasselbe Ereignisjournal und dieselbe Quellenidentität; alle Empfänger-Nullpunktprüfungen erfolgreich.

| Methode | Korrekte eindeutige Zuordnungen ideal / moderat / stark (je 41) | Mittlerer Fehler bei eindeutiger Entscheidung ideal / moderat / stark |
|---|---:|---:|
| Fibonacci fortlaufend | 0 / 0 / 0 | – / 2.165,363 m / 1.431,026 m |
| Prim-Bündel | 0 / 1 / 1 | – / 1.549,199 m / 1.531,623 m |
| Fibonacci-Bündel | 0 / 0 / 1 | – / 2.552,576 m / 1.146,959 m |
| Feste 7er-Bündel | 0 / 0 / 0 | – / 2.114,769 m / 1.484,992 m |
| Numerische Kontrolle fortlaufend | 16 / 9 / 2 | 364,654 m / 800,126 m / 1.443,662 m |

Die Fibonacci-fortlaufende Methode hatte unter idealen Bedingungen 40 mehrdeutige Zuordnungen und ein anfängliches Fenster ohne Evidenz; die wahre nächste Referenz war 38-mal unter den Kandidaten. Der Zielpunkt blieb unter idealen Bedingungen mehrdeutig (28 Kandidaten fortlaufend, 22 Prim-Bündel). Bei moderaten Störungen ergab die fortlaufende Fibonacci-Kodierung am Ziel fälschlich den Start; bei starken Störungen eine falsche Position um 603 m Wegfortschritt. Das letzte Prim-Bündel unter starken Störungen wählte fälschlich 2.310 m. Auch die numerische Kontrollmethode erkannte das Ziel am letzten Ablesezeitpunkt nicht zuverlässig. Die Start-Halt-Kontrolle konnte fälschlich Fortschritt anzeigen, z. B. 1.707 m in der fortlaufenden neuen Variante und 1.306 m im Prim-Bündel am letzten Ablesepunkt.

**Befund:** Die kontinuierliche Verarbeitung und Verlustfreiheit der empfangenen Marker funktionieren im Modell. Die hier gewählte grobe Fibonacci-Kodierung und Zusatzkalibrierung reichen nicht zur zuverlässigen Navigation; das Prim-Bündel schafft keine fehlende Ortsinformation. Dies ist ein negatives Ergebnis des konkreten Implementierungsvorschlags, kein physikalischer Test einer tatsächlichen TdR-Dichtewirkung.

## Reproduktion
Python 3.10+; Standardbibliothek; optional matplotlib.
```bash
python road_stream_fusion.py
python plot_road_stream.py
```
[Ergebnisse](results/Ergebnisse.json) · [Lokale Rohmarker und Auswertung](results/Marker_Rohdaten.jsonl.gz) · [Externe Kartenprüfung](results/Kartenvergleich.jsonl.gz) · [Ergebnisgrafik](results/Fahrt_Ergebnisse.png).

All data are synthetic except the archived street geometry. No operational navigation, actual GPS signal tracking, true space-density measurement, or nanometre precision is established.
