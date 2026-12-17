# v0.4.0 – Plektative RGB-Satellitennavigation – empfängerzentrierter Umweltfluss
17.12.2026 · Forschungskonzept Destiny Rai-Ko Pulvermacher; KI-unterstützter Versuchsaufbau. PORL v1.0.
Vorgänger: https://github.com/RaikoPulvermacher/Plectative-RGB-Satellite-Navigation

## Metapher und Aufbau
Der Empfänger bleibt unveränderlich bei (0,0,0). Es existiert keine absolute Fahrzeugposition, globale Uhr, metrische Distanz, Bahngleichung oder globale Kartenkoordinate. Eine lokale Umwelt bewegt sich in benannten Zuständen von vorne über den Empfänger nach hinten (oder umgekehrt); sie kann auch anhalten. Die Richtungszustände sind nur im Generator verfügbar. Die originale v0.2.0-Algebra, RGB-Kodierung, Markerstruktur und Mehrheitsschätzung werden unverändert importiert. Die neuen Bestandteile sind ein symbolischer Kanal, Umweltfluss und quellenbezogene Ereignishistorie. Ereigniszähler und Sender-/Empfänger-Uhren sind unabhängig initialisiert; Auswertung benutzt keine Szenenzeit. Der Kanal leitet Markerintervall, Frequenzband und Pegelband aus ordinalen Verzögerungszuständen ab. Diese Annahmen stellen keine abgeleiteten oder gemessenen Ausbreitungsgesetze dar; die Merkmale sind durch ihren Generator gekoppelt.

Zwei getrennte Versuche:
1. 24 sich lokal verändernde synthetische Satellitenquellen ohne geographische Ankoppelpunkte. Auswertung nur ihrer lokalen Signaländerungen, keine Zielpositionsaussage.
2. Acht hypothetische ortsgebundene Referenzstationen mit jeweils drei unabhängigen RGB-Quellen; die Zielidentität wird dem Empfänger vorgegeben (zusätzliche Information, keine GPS-Satelliten und keine tatsächlich vorhandenen Sender). Eine Vorbeipassage gilt als erkannt, wenn mindestens zwei der drei Zielquellen jeweils zwei Annäherungs- und danach zwei Entfernungsrelationen liefern. Eine genaue Ankunft, Richtungsbestimmung und Geschwindigkeit werden nicht berechnet.

## Versuchsresultat
540 Versuche / 16.740 lokale Ereignisse. Drei Störungsstufen mit jeweils 30 Wiederholungen in sechs Situationen. Alle Nullpunktprüfungen erfolgreich.
| Störung | Satellitenquellen richtig | falsch | offen |
|---|---:|---:|---:|
| ideal | 133.920 | 0 | 0 |
| moderat | 118.677 | 1.306 | 13.937 |
| stark | 79.470 | 4.546 | 49.904 |

| Zusatzversuch (30 je Zelle) | ideal | moderat | stark |
|---|---:|---:|---:|
| Ziel nach Vorbeifahrt erkannt, vorwärts | 30 | 29 | 6 |
| Ziel nach Vorbeifahrt erkannt, rückwärts | 30 | 29 | 6 |
| Ziel nach Vorbeifahrt erkannt, mit Pause | 30 | 29 | 3 |
| Fehlmeldung beim Halt vor Ziel | 0 | 0 | 0 |
| Ziel erkannt beim Halt genau am Ziel | 0 | 0 | 0 |
| Fehlmeldung bei nur bewegten Hintergrundquellen | 0 | 0 | 0 |

Vorbeipassage wird erst nach Rückgang des Signals festgestellt. Bei Halt am Ziel ohne anschließendes Entfernen bleibt das Ereignis unbestätigt (in allen 90 Halt-am-Ziel-Versuchen). Die Satelliten-only-Variante besitzt keine Zielquellenidentität; Zielerkennung ist daher nicht definiert, nicht ein negativer Genauigkeitsmesswert. Kein Nachweis realer GPS-Positionsbestimmung oder Nanometergenauigkeit.

Spiegelkontrolle: sechs Fenster der Vorwärts- und Rückwärtsbewegung eines symmetrischen Referenzquellensatzes produzieren byte-identische Markerobjekte und identische Auswertung. Die unbekannte Bewegungsrichtung ist mit diesen Beobachtungen allein nicht identifizierbar. Der Test demonstriert die Mehrdeutigkeit dieses Symbolmodells, keine allgemeine physikalische Aussage über reale GNSS-Messungen.
Uhrursprünge-/Reihenfolgetest: bestanden.

## Reproduktion
Python 3.10+, Standardbibliothek:
```bash
python receiver_flow.py
```
Optional `python plot_flow.py` mit matplotlib.
results/Ergebnisse.json: alle 540 Einzelergebnisse plus Aggregation.
results/Marker_Beispieldaten.jsonl.gz: je Störungsstufe und Szenario der erste Durchlauf (18 exemplarische Rohdatensätze mit insgesamt 558 Fenstern); alle weiteren sind über gespeicherte Seeds deterministisch reproduzierbar.
results/Spiegeltest.json: Marker und Auswertung der Spiegelkontrolle.
Keine Wiederholung der früheren metrischen Straßenfahrt: Die globale Karte wird in diesem Experiment bewusst entfernt. Keine reale Fahrt, kein einsatzfähiges Navigationssystem.
