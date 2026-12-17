# Plektative RGB-Satellitennavigation v0.2.0 – lokaler Nullpunkt
**Destiny Rai-Ko Pulvermacher** · ORCID 0009-0003-9431-1001 · 17.12.2026  
KI-unterstützter symbolischer Folgeversuch · PORL v1.0, siehe LICENSE.

## Ausgangspunkt
Der Empfänger ist für seine eigene Beobachtung immer der Nullpunkt (0,0,0).
Die empfangenen Quellen und ihre lokalen Markerbeziehungen ändern sich;
die Null dient als Kennung des lokalen Beobachters, nicht als globaler Ort.
Der erste Versuchsaufbau v0.1.0 hatte seine Testdaten noch mit klassischer
Geometrie erzeugt. Diese Variante entfernt auch diese geometrische Testwelt.
Sie ist daher **ein Protokoll-/Informationssimulationstest**, keine physikalische
Satellitenbahnsimulation und keine Simulation von elektromagnetischen Wellen.

## Durchführung
Python ≥3.10, nur Standardbibliothek:
```bash
python Plektativ_RGB_Lokaler_Nullpunkt.py
```
Ergebnisse: results/Ergebnisse.json sowie sämtliche lokalen Marker und
ausgewerteten Quellen in results/Lokale_Marker_Rohdaten.jsonl.gz.
Seed 421, 160 lokale Empfängerfenster je Störszenario, drei Kanalgruppen
R/G/B je Fenster, insgesamt 800 Fenster und 2.400 Quellenrelationen.
Ein Fenster bezeichnet allein eine lokale Auswerteaktion des Empfängers,
keine Gleichzeitigkeit der Sender. Quellen wechseln auch innerhalb der
Kanalgruppen ihre Identität; sie werden nicht mit den Raumachsen gleichgesetzt.

## Keine geometrische Testwelt, keine globale Uhr
- Jeder Sender hat eine eigene lokale Ereignisuhr mit eigenem Ursprung.
  Der Empfänger führt einen getrennten Zähler. Nur lokale Ereignisse bringen
  diese Zähler weiter. Es gibt keine zentrale physikalische Zeitachse.
- Sender- und Empfangsmarker desselben Ereignisses haben dieselbe opake ID.
  Die lokale Aufnahme eines Empfängers bestätigt den Empfang; ein
  passiver GPS-Empfänger quittiert nicht zurück an den Satelliten.
- Die Simulation erzeugt lediglich synthetische Symbolmuster: engerer,
  gleicher, weiterer Empfangsmarkertakt, empfangene Frequenz höher/gleich/
  niedriger, spektraler Pegel steigend/stabil/fallend. Diese Zuordnung
  ist ein vorgegebenes Testalphabet, keine empirische Theorie der
  Lichtausbreitung. Sender- und Empfängerzähler besitzen eine nominal
  vergleichbare Tickeinheit; Offset und separate Taktabweichung werden getestet.
- Die Verarbeitung verwendet Marker-IDs, lokale Intervallzählung,
  Vergleiche und die dreigliedrige plektative Algebra aus v0.1.0.
  Keine Newton-, ART-, SRT-, Bahnen-, Koordinaten- oder
  Entfernungsgleichungen, auch keine Geometrie im Generator.
  Das ist nicht buchstäblich mathematikfrei: lokale Zähl- und
  Vergleichsoperationen sind ausdrücklich Bestandteil des Protokolls.
- RGB hält die Herkunft der Informationsbeiträge fest; ein Quellenwechsel
  wird nicht als Bewegung des Autos interpretiert. Ein weißer RGB-Status
  ist keine Garantie für physikalische Wahrheit.

## Testergebnis
| Szenario | Beziehungen | korrekt | falsch | offen |
|---|---:|---:|---:|---:|
| Ideal | 480 | 480 | 0 | 0 |
| genau ein fehlerhaftes Merkmal pro Beziehung | 480 | 480 | 0 | 0 |
| Taktabweichung (Intervallkontrast gestört) | 480 | 480 | 0 | 0 |
| fehlende Endmarker | 480 | 366 | 0 | 114 |
| korrelierter Fehler (zwei Merkmale falsch) | 480 | 334 | 146 | 0 |
| Summe | 2400 | 2140 | 146 | 114 |

Diese Zahlen prüfen die Robustheit der Informationszuordnung gegenüber
künstlich gesetzten Fehlern. Die richtigen Zuordnungen bestätigen nur
die Erkennung des Testalphabets. Weil zwei synthetische Merkmale mit
derselben falschen Aussage die Mehrheitsentscheidung täuschen können,
darf Quellenfarbe nicht mit Wahrheit gleichgesetzt werden.

In den 800 Fenstern gab es 513 Wechsel von Quellenidentitäten.
Die automatischen Tests bestätigen:
- unterschiedliche Ursprünge aller lokalen Uhren, Reihenfolgewechsel und
  identische Duplikate ändern die Ausgabe nicht;
- widersprüchliche Duplikate werden erkannt;
- fehlende Daten erzeugen keine erfundene Beobachtung;
- der lokale Nullpunkt bleibt (0,0,0);
- numerische Fahrzeuggeschwindigkeit und Höhe werden nicht erfunden.

## Frage Geschwindigkeit und Höhe
Ein Nullpunkt am Empfänger beschreibt die eigene Position bezüglich
seines lokalen Bezugssystems. Höhe ist eine räumliche Beziehung zu einer
Referenz (beispielsweise Erdoberfläche); Geschwindigkeit ist eine
Änderung bezüglich einer anderen Referenz. Der reine Symbolgenerator
gibt **keine** quantitative Abbildung zwischen diesen physikalischen
Größen und den Marker-/Frequenzmustern an. Daher kann das Verfahren
in diesem Versuch keine metrischen km/h oder Höhenmeter erschließen.

Das Programm enthält bewusst ein Gegenbeispiel zur Identifizierbarkeit:
den exakt gleichen Markeraufzeichnungen werden zwei unterschiedliche
hypothetische Fahrzeugzustände zugeordnet. Weil im Symbolgenerator
keine Abbildung von Geschwindigkeit und Höhe auf die Marker festgelegt
ist, kann der Auswertungskern nicht zwischen diesen Zahlen wählen.
Das ist kein Experiment mit zwei realen Autos und kein Beweis, dass sie
notwendig dieselben realen Signale empfangen würden.

Der nächste wissenschaftliche Schritt ist ein **Messdatenversuch**: lokale
Rohdaten realer Satellitensignale (Marker, Empfangstakt, Frequenz,
spektrale Leistungsdichte) und unabhängig gemessene Fahrzeuggeschwindigkeit
und Höhe ausschließlich zur nachträglichen Validierung. Die KI müsste
die Beziehungen aus beobachteten Mustern erschließen. Es muss nicht
eine globale Zeit-/Koordinatenberechnung vorgegeben werden, jedoch muss
prüfbar sein, wodurch ein Kilometer pro Stunde oder ein Meter Höhe
physikalisch bestimmt wird. Nanometergenauigkeit wurde nicht untersucht
oder nachgewiesen.

## Quellen und Anschluss an v0.1.0
- Tensor der Realitäten, DOI https://doi.org/10.5281/zenodo.18727529
- Lokale Struktur von Raum, Gravitation, Zeit und Materie, 16.12.2026,
  E.2–E.7 (Doppelmarker und lokale Aufzeichnung):
  https://github.com/RaikoPulvermacher/Lokale-Struktur-Raum-Gravitation-Zeit-Materie
- Plektative RGB-Informationsfusion v0.1.0:
  https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction
- Plektative RGB-Satellitennavigation v0.1.0, privater Versuchsbericht 17.12.2026.
- PORL v1.0, https://doi.org/10.5281/zenodo.18757232

Die Autorin entwickelte den lokalen Empfänger-Nullpunkt im Dialog als
Fortsetzung des ersten GPS-Experiments; ChatGPT setzte die
Symbolmuster, Mehrheitsregel, Teststörungen und Kontrollversuche um.
