# v0.9.1 — Dynamische algorithmische Zusammenführung mit originalem TensorSim 1.17
**18.12.2026 • Forschungskonzept: Destiny Rai-Ko Pulvermacher • PORL v1.0**

## Präzisierte Vorgabe und Abgrenzung

Die Urheberin bat um tatsächliche Kopplung von TensorSim und v0.8, ohne statische Entfernungstabelle, eigenmächtige physikalische Interpretation, neu erfundene Doppler-Ersatzformel, Lorentz-Transformation oder globale Uhr. Nach ihrer Präzisierung verwendet der Hauptversuch die Standardkonfiguration des **tatsächlich ausgeführten, unveränderten** TensorSim-Originalcodes (interne Version 1.17, SHA-256 im Ergebnisbericht); die Originaldatei wird nicht erneut veröffentlicht. Das erreichte Ergebnis ist eine echte programmatische Zustands-/Phasenbeobachtung im Empfänger und **keine physikalisch definierte Signal-Ausbreitungskopplung**. Die separate frühere Variante mit dem v0.9.0-Laufzeitadapter ist ausdrücklich nicht der neue Hauptversuch.

## Reproduktion

Python 3.10+ plus numpy, pandas, matplotlib (Original-TensorSim-Abhängigkeiten).
```bash
python standard_live_trial.py /pfad/zur/originalen/TensorSim-Datei.py
python compact_raw.py
```

Der Originaldatei-Hash wird geprüft. [Ergebnisse](results/Ergebnisse.json), [Laufprotokoll](results/run.log), [Rohdaten](results/). Die normalen v0.8-Moduldateien [vehicle_trial.py](vehicle_trial.py), [vehicle_receiver.py](vehicle_receiver.py) und [stream_fusion.py](stream_fusion.py) bleiben inhaltlich unverändert. Route und Fahrzeugregler wie v0.8.0. Der separate Legacy-Vergleich kann über `python live_navigation.py /pfad/zur/originalen/TensorSim-Datei.py` reproduziert werden; dieser schreibt in results/ und sollte daher nur in einer separaten Kopie des Versuchsordners ausgeführt werden. Seine bereits erzeugten archivierten Ergebnisse sind in [previous_adapter_control/results](previous_adapter_control/results/) abgelegt.

## 1. Original-TensorSim-Verifikation

Der Hauptversuch ruft die Originalfunktion run_simulation in der Standardkonfiguration auf (nur XYZ-Ausgabe und Plots deaktiviert). Die tatsächlichen unveränderten Rohdaten sind enthalten:
- [Standard-Knoten](results/original_standard_nodes.csv.gz) – 3.133.
- [Standard-Schalen](results/original_standard_shells.csv.gz) – 241.
- 129.600 Ticks pro Umdrehung.
- omega_base, omega_eff, alpha, Belegung, phi_tick, theta_tick, trichter_depth.
- Originaler Zusammenhang omega_eff = omega_base * (1 + alpha), direkt auf allen Schalen exakt überprüft.
- Originaler Cone-Batch mit aktivierter Option: [Knoten](results/original_cones_nodes.csv.gz), [Schalen](results/original_cones_shells.csv.gz), [Cone-Struktur](results/original_cones.csv.gz), [Interaktionen](results/original_cone_events.csv.gz). Vier Interaktionen bei 50 originalen Versuchen, zwei merge und zwei absorb, keine Repulsion in genau diesem Standardlauf. Die ursprüngliche Repulsionsregel bleibt erhalten; der separate Profiltest verifiziert auch eine nicht-null Phasenstoßfolge.

## 2. Live-Schnittstelle

[LiveTensor](live_tensor.py) lädt die exakte Originaldatei und ruft sie für die Startknoten und Schalen mit rot_steps=0 (originaler Startzustand ohne vorherige Phasenentwicklung) und zunächst cone_mode=off auf. Die ursprüngliche Funktion apply_cone_events wird nur im Speicher durch Yield-Pausen nach jedem versuchten Schleifendurchlauf instrumentiert; Originalquelltext auf der Festplatte, Bedingungen, Zufallszahlengenerator und Interaktionsregeln bleiben unverändert. Der fortlaufend identische Zustand wird nach jedem Software-Ereignis fortgeführt. Cone-Arbeit läuft bis zur originalen Höchstzahl (50 Versuche bei Standardparametern); danach schreiten die Phasen weiter fort. Bei aktivierten Kegeln werden die Anfangsknoten vor statt nach der Cone-Simulation gemäß ursprünglichem Nullschritt ohne Cone-Aktivierung initialisiert, damit die späteren Interaktionen nicht bereits vorweggenommen werden. Das weicht in der zufälligen Platzierungsreihenfolge vom ursprünglichen Batch mit Kegeln ab, nicht in der Phasen- oder Kegelregel. Die Kegelinteraktionen verändern nach Originalcode Kegelzugehörigkeit bzw. Phasenstöße; die Schalenbelegungs- und Alpha-Werte werden von dieser Originalroutine nicht laufend neu geschrieben.

Die originale Phasenformel (omega_eff * dt * turn_ticks * rot_steps mit Modulo und den original kumulierten Phasenstößen) wird schrittweise zugänglich gemacht. Automatische Prüfungen für Standardprofil und die zwei vorigen Profile zeigen: identische ursprüngliche Cone-Ereignisfolgen, Endstrukturen, Phasenstöße und Phasenwerte ohne Cone-Ereignisse gegenüber der unveränderten Batchfunktion (Phasenvergleich mit numerischer Rundungstoleranz von 1e-8 Tick). Die Originalwerte werden nicht in Hz, Sekunden oder Meter umgerechnet.

[standard_live_trial.py](standard_live_trial.py) führt v0.8s gewöhnliche Signale und den Fahrzeugregler aus und verbindet die tatsächlich erzeugten Marker per Ereignis-ID mit den originalen Phasezuständen unmittelbar vor/nach dem **Software-Ereignisschritt**. Dieser Schritt ist ausdrücklich kein gemessener physikalischer Sende-/Empfangszeitpunkt von TensorSim und keine Kalibrierung zwischen dt und Fahrzeugsekunde. Die normale lokale Uhr und die Fibonacci-Signalpfadannahmen aus v0.8 bleiben unverändert; die Simulation bleibt symbolisch. Der zusätzliche PhaseObserver erhält die tatsächlich erhobenen nativen phi_tick-/theta_tick-Werte im Speicher, vergleicht dieselben Knoten und bewahrt die Phasendifferenzen (Modulo der originalen Umdrehung, unveränderte Tick-Einheit). Er verarbeitet keine Entfernungs- oder Geschwindigkeitswahrheitswerte. Die Fahrzeuggeschwindigkeit ist weiterhin ein eigener simulierter Sensorwert, wie v0.8. Mehrere empfangene Quellen, die dieselbe native Beobachtung tragen, werden als getrennte Quellen mit gemeinsamen beobachteten Phasen erkannt; die Beobachtung selbst wird nur einmal gezählt. Der Empfänger führt den bestehenden additiven RGB- und Prim-Journalaufbau, lokalen Nullpunkt (0,0,0) sowie Kartenbezug fort.

**Grenze der Schnittstelle:** TensorSim hat weder eine Funksender-/Empfängerausbreitungsfunktion noch eine Definition, welcher Teil des TensorSim-Feldzustands örtlich in einem realen empfangenen Funksignal messbar ist. Eine vollständige native Zustandstabelle ist hier als Softwarebeobachtung übergeben, nicht als physikalisch nachgewiesene lokale Funkmessung ausgegeben. Kein Knoten wird willkürlich einem Satelliten, einer geografischen Position oder einer Entfernung zugewiesen. Die PhaseObserver-Ausgaben werden nicht als zusätzliche physikalische Positionskorrektur verwendet. Die physikalische Abbildung bleibt ausdrücklich offen, und dies ist keine Bestätigung der TdR-Physik.

## 3. Hauptversuch und Kontrollen

5.222,582 m der zuvor verwendeten festgelegten Kartenroute, 12 Quellen, 9 Haupt-/Kontrollfahrten, 42.230 empfangene ordinary v0.8 Marker, 3.200 unterschiedliche Phaseänderungsbeobachtungen über die aktiven Empfangsfahrten. Keine globale Uhr als Eingang des Empfängers. Alle tatsächlichen Phasezustände aus dem archivierten Rohformat wurden für jeden Schritt exakt rekonstruiert und anhand des SHA-256 verglichen.

| Kontrolle | Zielabweichung beim gemeldeten Erreichen | Native Phaseänderungsbeobachtungen |
|---|---:|---:|
| Ideal, Standard-TensorSim | 0,000 m | 457 |
| Moderat | −10,936 m | 458 |
| Vollständiger Satellitenausfall | −10,936 m | 0 |
| Fahrzeugmessung +1 % | −52,382 m | 454 |
| Fahrzeugmessung −1 % | +52,417 m | 466 |
| Stillstand | kein Ziel; 0 m Bewegung | 450 |
| Falscher Anfangsanker +150 m | +150,000 m | 457 |
| Standard-TensorSim mit Kegeln | −10,936 m | 458 |
| Eingefrorener TensorSim | −10,936 m | 0 |

Im moderaten dynamischen Lauf sind alle gewöhnlichen v0.8-Marker identisch zum eingefrorenen Lauf und zum dynamischen Lauf mit Cone-Aktivierung; nur die tatsächlichen zusätzlichen nativen Zustandsbeobachtungen ändern sich. Der originale Standard-Cone-Lauf zeigt vier Interaktionsbeobachtungen (zwei merge, zwei absorb). Theta bleibt in den Originalregeln in dieser Testanordnung konstant. Die Karte verbessert sich nicht ohne physikalisch definierte Positionsschnittstelle. Damit sind eine beobachtbare **algorithmische Kopplung und ihre fehlende physikalische Rückwirkung** getrennt nachgewiesen; keine reale Navigation oder Nanometergenauigkeit.

### Rohdatenformat

- Die Original-Batch-CSVs und initialen/finalen Live-Knoten- und Schalentabellen sind vollständige native Ausgaben.
- Die einzelnen live marker JSONL-Dateien enthalten gewöhnliche lokale Zeitmarker, originale Decodierung, paarweise Native-Phase-Beobachtung, Hash und Referenz auf native Phasezustände.
- `native_trace_*.jsonl.gz` enthält alle Schritt-/Interaktionsreferenzen und die IDs der exakt archivierten Float64-Roharrays. Die Dateien `raw_arrays_*.npy.gz` halten sämtliche unterschiedlichen nativen unmodulierten Drifts und kumulierten Phasenstöße ohne numerische Rundung oder Informationsverlust. [Index](results/trace_array_index.json). Originale Phasewerte pro Knoten werden mit Anfangsphase, Shell-ID, originalem Drift, kumuliertem Kick und Original-Modulo exakt wiederhergestellt. Jede rekonstruierte Phase wurde beim Hauptlauf bitgenau gegen den gespeicherten SHA-256 verglichen.
- `python compact_raw.py --restore /pfad/ausgabe` expandiert die vollständige rohe Trace-JSONL. `--legacy` bezieht sich auf den vorherigen Adapterversuch. Auch die Dekompression aller Trace-Felder wurde gegen das Original geprüft.
- Tatsächliche Wegposition erscheint ausschließlich als Auswertungswert in `*_drive.jsonl.gz`, nicht als Empfängerinput.

## 4. Historischer, ausdrücklich hypothetischer v0.9.0-Adapter-Kontrollversuch

[Bericht und Rohdaten](previous_adapter_control/results/Ergebnisse.json). Dieser Versuch wurde vor der präzisierten Standardkonfigurationsanweisung ausgeführt. Er nutzt das zuvor gewählte nicht-standardmäßige linear belegte Profil mit 1.881 Knoten und kopiert die **bereits in v0.9.0 verwendete hypothetische** Tick-Kosten-Zuordnung, jetzt mit tatsächlich fortlaufend aktualisiertem TensorSim. Dieser Zweig ist NICHT Bestandteil der nativen Hauptauswertung. Bei gleichem virtuellen Bewegungsverlauf und identischen Sendemarkern ändern sich 2.952/3.012 Empfangsmarken, wenn TensorSim läuft statt eingefroren ist. Dieser Kausaltest gilt nur innerhalb der vorherigen künstlichen Laufzeitzuordnung, nicht für physikalische Funkwellen. Die vorab unverändert kalibrierte Karte funktioniert schlechter bei dynamischem Zustand: +1% Fahrzeugmessbias, eingefrorener Zustand −2,291 m, dynamischer Zustand −43,881 m; 85 von 454 Ausgaben aufgelöst, 369 offen. Ohne Referenz −52,382 m. Diese Negativergebnisse bleiben erhalten und werden nicht als neue Physik ausgegeben.

## English summary

The original TensorSim standard configuration (241 shells, 3,133 nodes, 129,600 ticks/turn) is executed unmodified. Its live phase and cone rules are exposed through a resumable execution interface; original v0.8 vehicle/marker navigation remains unchanged. The native phase observer actually compares live phase values attached to normal marker events, without conversion to distance, seconds or Hertz. The waveform-to-native-field and position-measurement interface is undefined in the original model and no invented physical mapping is used in the main experiment. Nine scenarios, 42,230 markers, 3,200 distinct changed phase observations; identical ordinary marker records and map errors with live or frozen TensorSim. A prior hypothetical adapter control with nonstandard shell occupancy is separately archived; under that explicit old assumption actual live phases change arrival markers but break the fixed calibration. No real-world GNSS, physical theory or nanometre accuracy was demonstrated.

## Forschungsgrundlagen / Research lineage
- [Tensor der Realitäten, DOI 10.5281/zenodo.18727529](https://doi.org/10.5281/zenodo.18727529)
- [Tensor-Sim v1.17.1, DOI 10.5281/zenodo.18301082](https://doi.org/10.5281/zenodo.18301082) (related published work; exact input file in this trial uses internal v1.17 and a verified SHA-256)
- [Lokale Struktur von Raum, Gravitation, Zeit und Materie](https://github.com/RaikoPulvermacher/Lokale-Struktur-Raum-Gravitation-Zeit-Materie), unveröffentlichtes Manuskript, 16.12.2026, E.2–E.7 (Doppelmarker und lokale Aufzeichnung).
- [Plectative RGB Spatial Reconstruction](https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction)
- [Vergleichsarbeiten und Referenzen](../../research/Wissenschaftliche_Referenzen.md)
