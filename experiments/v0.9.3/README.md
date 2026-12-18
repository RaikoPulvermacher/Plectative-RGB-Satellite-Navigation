# v0.9.3 – Direkte plektative Markerfusion mit TensorSim 1.17
**18.12.2026 · Destiny Rai-Ko Pulvermacher · PORL v1.0**

Fortsetzung von v0.8 und der nativen Integration v0.9.1 auf ausdrückliche Anweisung: keine zusätzlich erfundenen Umrechnungen, keine Kalibrierung aus v0.9.2, keine erzwungenen Resultate. Fehler bleiben im Ergebnis. Die älteren Entwicklungsstände werden nicht überschrieben.

## Algorithmische Schnittstelle

1. Original-TensorSim-Datei anhand SHA256 prüfen und unveränderte Originalfunktion ausführen. Standard: 241 Schalen, 3.133 Knoten, 129.600 Ticks pro Umlauf. Originalschalen und -knoten speichern; `omega_eff = omega_base * (1 + alpha)` ist exakt geprüft.
2. Bestehenden v0.9.1-Live-Adapter unverändert verwenden. Er pausiert bei aktivierten Kegeln die originale Cone-Schleife im Speicher und verwendet die ursprüngliche Phasenentwicklung. Keine Änderung der bereitgestellten Originaldatei. Native Phasenänderungen und tatsächliche Kegelinteraktionen werden erfasst; getrennte Ausgaben für Software-Zustand und Fahrt.
3. Bestehende v0.8-Fahrt und Signalquelle verwenden. Jede empfangene Marker-ID verknüpft unveränderten Sender-/Empfänger-Uhreneintrag, Quellen-ID, eine äußere Quelle (1), additive RGB-Information, geordnete Fibonacci-Dichtefolge und tatsächliche native Phasenbeobachtung an den Software-Ereignisgrenzen.
4. Bestehende Prim-Bündelung (1, 1, 2, 3, 5, 7, 11, …), äußere Quellenzählung und innere Markerzählung beibehalten. Neu: jedes Bündel enthält die nach Quelle geordneten Markerhistorien mit Uhrenbezug und Referenzen auf die konkreten nativen Phasenpaare. Ein gemeinsam beobachteter TensorSim-Zustand ist keine zusätzliche unabhängige Messung pro Sender. Reihenfolge und Referenzen werden für alle Bündel geprüft.
5. Empfänger bleibt (0,0,0); Kartenfortschritt wird aus der bestehenden lokalen Fahrzeugmessung fortgeschrieben. Der Auswerter erhält keine wahre Wegstrecke oder Geschwindigkeit. Diese werden nur im externen Simulator und in der separaten Ergebnisprüfung verwendet. Fehlende Vorgängermarker werden nicht ergänzt; der unveränderte v0.8-Uhrenvergleich bezieht sich bei Lücken auf den zuletzt empfangenen Marker und kennzeichnet die Lücke.

Es gibt keine zusätzliche Lorentz-Transformation, SRT-Frequenzberechnung, globale Uhr als Voraussetzung, Kalibriertabelle, Schwellwert-basierte Bandkorrektur oder Umwandlung von Omega/Phase in Hertz, Meter und Sekunden. Die Zuordnung zweier Software-Zustände zu einem Marker ist eine technische Schnittstelle, keine physikalische Signallaufzeitregel.

Die gemeinsame Marker-ID entspricht dem Gedanken des Doppelmarkers in der Arbeit *Lokale Struktur – Raum, Gravitation, Zeit, Materie*, Abschnitt E.4 ([GitHub-Quellen siehe Haupt-README](../../README.md)). Dieser v0.8-Kanal bildet die beidseitige Zeitaufzeichnung ab, nicht den dort zusätzlich beschriebenen Rückkanal einer quittierten Funkübertragung. Eine physikalische Trichter-, Dichte- oder Phasenzuordnung zum tatsächlichen Funkkanal ist hier nicht implementiert.

## Ergebnisse (ausgeführte Versuche)

Referenzroute: Rathaus Bad Brückenau – Oberleichtersbach Ortsmitte, 5.222,582 m (bestehende Karte). Drei vollständige virtuelle Fahrten, ein Halt-Test und zwei gepaarte 40-Ereignis-Kontrollfahrten. Insgesamt 17.315 Marker, 478 Prim-Bündel einschließlich Schlussreste. Alle rekonstruierten Markerreihenfolgen, Dichtefolgen und nativen Phasenreferenzen stimmen mit ihren aufgenommenen Datensätzen überein.

| Lauf | Marker | Bündel | Zielabweichung / tatsächlicher Weg relativ zum Ziel |
|---|---:|---:|---:|
| Ideal | 5.484 | 149 | 0 m |
| Moderate Störung | 5.218 | 135 | −10,936 m |
| +1 % Fahrzeugmessbias, Kegel aktiv | 5.173 | 134 | −52,382 m |
| Halt (40 Ereignisse) | 480 | 20 | kein Ziel; 0 m gefahren |
| Kontrollfahrt A | 480 | 20 | kein Ziel; 320 m gefahren |
| Kontrollfahrt B | 480 | 20 | kein Ziel; 359,96 m gefahren |

Die ideal exakte Position stammt aus dem idealen Fahrzeug-Geschwindigkeitssensor und der vorgegebenen Karte, nicht aus einer unabhängig bestimmten Satellitenposition. Vier originale Kegelereignisse im Kegelversuch, 50 Versuche der Cone-Schleife. Die Phase phi ändert sich live; theta bleibt in diesen Läufen konstant.

**Kontrollfall:** Die zwei getrennt simulierten Fahrten A und B haben exakt gleiche empfangene Datensätze (je 480 vollständige Marker einschließlich nativer Phasenbeobachtungen), exakt gleiche Prim-Bündel und gleiche Fahrzeug-Sensoreingaben. Der Auswerter zeigt in beiden Fällen 340 m Kartenfortschritt. Die tatsächlichen Wege unterscheiden sich um 39,96 m. Die Mehrdeutigkeit entsteht im übernommenen synthetischen v0.8-Kanal, dessen ganzzahlige Bewegung in Pfadzellen (mm // 1000) diese beiden Fälle identisch überträgt. Das ist keine Aussage darüber, dass reale GPS-Messungen oder der TdR physikalisch dieselben Signale erzeugen. Diese beiden künstlichen Sensoreingaben wurden bewusst identisch gewählt, um die Information des Kanals zu prüfen; der Fehler wird nicht behoben.

**Befund:** Direkte, verlustfreie algorithmische Zusammenführung der aufgenommenen Informationen funktioniert. Eine unabhängige metrische Positionsbestimmung aus den Satelliten bleibt offen: ihr Ausgabezustand ist `null`, ebenso die Satellitenkorrektur. Das bedeutet *nicht bestimmt*, nicht null Abweichung. Keine künstliche Beziehung für eine gewünschte Lösung eingeführt.

## Ausführung und Rohdaten

Python mit NumPy, pandas, matplotlib (Original-TensorSim-Abhängigkeiten):
```bash
python strict_trial.py /pfad/zur/originalen/tensor_sim_v117-1-2.py
```
Originaldatei SHA256: `85dca6dd3b2bc4d19bba3533812ce5f961e4f22a282f3b3f8e2e3c0efaf7794e`. Die bereitgestellte Originaldatei wird nicht erneut veröffentlicht.

- [Ergebnisse.json](results/Ergebnisse.json): alle Summen, Ausführungsparameter, Kontrollbefunde, Rohdaten-Dateireferenzen.
- `*_inputs.jsonl.gz`: sämtliche lokale Fahrzeugeingaben und zusammengeführte Marker mit Originaluhrwerten, geordneter Dichte, Phase-IDs und tatsächlichen Phaseänderungsbeobachtungen. Keine externen Wahrheitskoordinaten.
- `*_prime_bundles.jsonl.gz`: direkter gemeinsamer Bündel-Datensatz mit vollständiger Markerreihenfolge und quellengeordneten Historien.
- `*_external_evaluation.jsonl.gz`: ausschließlich externe Weg-Wahrheit, Fahrzeug-Kartenfortschritt und Fehler.
- `original_standard_*.csv.gz`, `initial_nodes_*`, `last_nodes_*`, `last_shells_*`: originale bzw. live erzeugte Rohzustände einschließlich Schalenbelegung, Alpha, Omega, Trichter und Phase.
- `native_trace_*.jsonl.gz`: verlustfrei faktorisierte Phase-Rohdaten. Jede tatsächlich erzeugte Phase wird aus Originalknoten, nativer Drift und nativen Kegel-Phasenkicks rekonstruiert und anhand SHA256 geprüft. `*_cone_events.json`: tatsächliche Ereignisse.
- [strict_trial.py](strict_trial.py): neue Datenverknüpfung und Versuchssteuerung; die v0.8- und v0.9.1-Komponenten sind unverändert übernommen.

## English summary

Direct plectative RGB, ordered Fibonacci, prime-group, double-clock-marker and native TensorSim phase records are combined by event identity, without the additional calibration of v0.9.2 or any invented physical transfer equation. All 17,315 received markers and 478 bundles are preserved; their order, density paths and native phase references are verified. The misleadingly exact ideal route estimate is supplied by the ideal simulated vehicle sensor. Independent satellite positioning and metric correction remain undetermined (null). Two matched synthetic runs with identical inputs and different true paths expose an ambiguity in the unchanged v0.8 generator, not in real-world satellite measurements. The original source is not redistributed; the exact file fingerprint and actual raw output are archived.


Die Trace-Dateien sind zusätzlich verlustfrei faktorisiert und dedupliziert (`trace_array_index.json`, `raw_arrays_*.npy.gz`). Wiederherstellung: `python compact_raw.py --restore restored_traces`. Die Wiederherstellung wurde gegen die direkt in v0.9.3 erzeugten Datensätze geprüft: identische dekodierte Records und bitidentische Float64-Arrays (JSON-Feldreihenfolge kann abweichen). Für eine erneute kompakte Archivierung nach einem frischen Lauf: `python compact_raw.py`.
