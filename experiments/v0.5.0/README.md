# v0.5.0 – TdR-Fibonacci-Dichtealphabet, primzahlbasierte Bündelung und plektativer RGB-Signalstrom

**Forschungskonzept:** Destiny Rai-Ko Pulvermacher · 17.12.2026 · [PORL v1.0](LICENSE).
**Status:** Getesteter symbolischer Informationsstrom-Prototyp; kein physikalisch validiertes Signalmodell und kein einsatzfähiges GNSS. / Tested symbolic information-stream prototype; no validated RF model or operational GNSS.

## Verbindung der drei Ebenen

Die Urheberin führte zur bisherigen plektativen Raumrekonstruktion und Satellitenidee den Tensor der Realitäten (TdR) zurück. Sie unterscheidet inneren Aufbau (Fibonacci-Dichteabstufungen) und äußere Existenz (eine Einheit für den Beobachter, auch wenn sie intern vielfältig ist). Die Primstruktur soll die empfangene Information bündeln. Eine Eins darf im vorgeschlagenen Protokoll an beiden Anfangspositionen der Folge 1, 1, 2, 3, 5, 7, 11, 13, … stehen; Eins ist dabei bewusst keine Primzahl im üblichen mathematischen Sinn.

Formaler Kandidat, nicht die Behauptung einer fertig definierten neuen Algebra:
- Eine Quelle hat stabile, opaque Identität und ein RGB-Element; als beobachtete Existenz zählt sie einmal, unabhängig von der Anzahl ihrer inneren Marker.
- Ein innerer Marker enthält lokale Sender-/Empfängerzähler, Vorgängerkennung und eine hypothetische Density-Payload. Die beiden Einsen sind als Positionen in den geordneten Folgen unterscheidbar.
- Erhaltende plektative Addition aus v0.2.0: B=(1,0,0), G=(0,1,0), R=(0,0,1); Additionsoperation `plus` unverändert importiert. Keine plektative Multiplikation im Auswertungskern. Distinkte Quellen derselben Farbe bleiben durch IDs getrennt.
- Die vorgeschlagene primzahlbasierte Verarbeitung bündelt jeweils 1, 1, 2, 3, 5, 7, 11, 13, … **empfangene Marker**. Die Häufigkeit von Markerereignissen und die Zahl verschiedener Quellen in einem Bündel werden separat gespeichert. Die konkrete Regel der Bündelgrößen ist eine Implementierungsentscheidung für diesen Test; die Urheberin hat keine abschließende Bündelungsrechenregel festgelegt.
- Marker werden einzeln fortlaufend verarbeitet; Bündel sind lokale Sichten auf ein Ereignisjournal, keine synchronen Zeitfenster. Eine unvollständige letzte Gruppe wird nicht künstlich aufgefüllt. Der Empfänger bleibt bei (0,0,0); kein globaler Zeitbezug, keine Weltkoordinaten, keine Mehrheitsentscheidung oder metrische Ortung.

Quellen: [Tensor der Realitäten](https://doi.org/10.5281/zenodo.18727529), [mathematische RGB-Grundlagen](https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction/blob/main/research/Mathematische_Grundlagen.md), [v0.4.0](../v0.4.0/README.md), [Entwicklungsplan](../../research/Naechster_Versuch_Kontinuierlicher_Signalstrom.md).

## Versuch

90 Generator-Realisierungen (30 Seeds je drei Szenarien), in je zwei gepaarten Payload-Varianten = 180 Stream-Durchläufe; fünf Verarbeitungsverfahren je Stream = 900 Methodenbewertungen. Je Stream 512 ursprünglich erzeugte Marker, 24 Quellen. Ideale Signale, absichtliche Verluste/Duplikate und absichtliche widersprüchliche Wiederholungen. Vergleiche: primzahlbasierte Größen, Fibonacci-Größen, fortlaufende natürliche Größen, feste 7er-Bündel und Einzelmarker. Alle Methoden sehen exakt denselben Markerstream pro Vergleich.

Zwei voneinander abgegrenzte künstliche Kanäle:
1. **Geordnet:** Die gesamte Dichtefolge wird vom Generator ausdrücklich als Payload eingetragen. Das ist eine obere Grenze für den Informationsverlust der Verarbeitung, kein Nachweis, dass reale Funksignale diese Folge offenbaren.
2. **Additiv komprimiert:** Nur die Summe der Dichtecodes steht im Marker. Ein fester, vorgegebener synthetischer Katalog von zwölf Dichtefolgen wird für die Kandidatenerkennung verwendet. Diese Kompression ist eine Testannahme, kein Ausbreitungsgesetz.

## Ergebnisse (Prim-Bündelung; je Payload-Variante 15.360 erzeugte Marker pro Szenario)

| Störung | Empfangene eindeutige Marker-IDs | Geordnet: richtige eindeutige Pfade | Additiv: richtige eindeutige Pfade | Additiv: mehrdeutig | Widerspruch offen |
|---|---:|---:|---:|---:|---:|
| Ideal | 15.360 | 15.360 | 3.860 | 11.500 | 0 |
| Verlust/Duplikat | 13.489 | 13.489 | 3.403 | 10.086 | 0 |
| Widerspruch | 15.360 | 14.436 | 3.642 | 10.794 | 924 |

Verluste: 1.871 ursprünglich erzeugte Marker nicht angekommen; 2.410 identische Duplikate dedupliziert; 1.578 empfangene Marker mit fehlendem Vorgänger markiert. Widersprüche werden gespeichert und von eindeutigen Dichteentscheidungen ausgeschlossen. Bei Konflikten bleibt der zuerst gespeicherte Datensatz als solcher archiviert; er wird nicht als sichere Wahrheit ausgegeben.

**Alle fünf Methoden rekonstruieren exakt dasselbe empfangene Ereignisjournal und liefern dieselben Pfadklassifikationen** in diesem Experiment. Es wurde kein exklusiver Informationsgewinn der Prim-Bündelung nachgewiesen. Unterschiede in der Größe und Anzahl der Gruppen sind beobachtbar.

| Methode | Anzahl Bündel, idealer additiver Kanal (30 Durchläufe) | Größtes Bündel | Eindeutig richtig / mehrdeutig |
|---|---:|---:|---:|
| Prime | 630 | 61 | 3.860 / 11.500 |
| Fibonacci | 390 | 144 | 3.860 / 11.500 |
| Natürlich | 960 | 31 | 3.860 / 11.500 |
| Fest 7 | 2.220 | 7 | 3.860 / 11.500 |
| Einzelmarker | 15.360 | 1 | 3.860 / 11.500 |

Gegenbeispiele: (1,1,2,3) und (1,1,5) haben beide die additive Summe 7; die Dichtefolge ist daraus nicht eindeutig bestimmbar. Die gleichfarbige Summe zweier Marker bewahrt ihre Reihenfolge nicht, wenn man das Ereignisjournal entfernt. Strukturierung erhält Information, erzeugt aber in diesem kontrollierten Beispiel keine zuvor verlorene Information. Das Quellenregister und seine plektative Farbkomposition müssen daher von der Dichtegeschichte und Ereignisreihenfolge unterschieden werden.

## Reproduktion / Reproduce

Python 3.10+; keine Drittanbieterpakete. `python stream_fusion.py`

- [Ergebnisse.json](results/Ergebnisse.json) – aggregierte Kontrollvergleiche und Hypothesen.
- [Einzelresultate.jsonl.gz](results/Einzelresultate.jsonl.gz) – alle 900 Methodenbewertungen.
- [Marker_Buendel_Beispiele.json.gz](results/Marker_Buendel_Beispiele.json.gz) – sechs exemplarische Streams mit lokalen Rohmarkern, separat gespeicherter Testwahrheit und Bündeln; alle weiteren Streams sind durch Seeds reproduzierbar.

No real measurement or actual navigation experiment is claimed. The prototype samples a discrete stream of marker events, not a continuous analogue RF waveform. The physical mapping from spatial density to received frequency, phase, amplitude or delay remains an open hypothesis.
