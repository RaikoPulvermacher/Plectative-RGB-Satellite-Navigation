# Plectative RGB Satellite Navigation
## Plektative RGB-Satellitennavigation – lokale Marker, Informationsfusion und Empfänger-Nullpunkt

**Forschungskonzept / Research concept:** Destiny Rai-Ko Pulvermacher · [ORCID 0009-0003-9431-1001](https://orcid.org/0009-0003-9431-1001)  
**Entstehung / Origin:** 17. Dezember 2026  
**Status:** Experimentelle synthetische Python-Prototypen und dokumentierte Folgeversuche; keine bestätigte alternative Raumtheorie, kein einsatzfähiges GNSS. / Experimental synthetic Python prototypes and documented follow-up trials; not validated alternative physics or an operational GNSS.  
**Lizenz / Licence:** [Pulvermacher Open Research License (PORL) v1.0](LICENSE) · DOI [10.5281/zenodo.18757232](https://doi.org/10.5281/zenodo.18757232).

Die Forschungsfrage ist, ob ein Empfänger aus unabhängigen lokalen Aufzeichnungen, Doppelmarkern, Frequenz- und Spektralinformationen sowie plektativen RGB-Quellenbeziehungen Navigationsinformation erschließen kann, ohne eine globale Uhr oder eine geometrische Weltbeschreibung im Auswertungskern vorauszusetzen. Der Empfänger ist in Version 0.2.0 für die eigene Darstellung immer der lokale Nullpunkt (0,0,0).

The research question is whether a receiver can derive navigation information from independent local records, double markers, frequency and spectral information, and plectative RGB source relations without presupposing a global clock or geometric world description in the inference core. In version 0.2.0, the receiver is always its own local origin (0,0,0).

## Forschungsgrundlagen / Research lineage

- **[Tensor der Realitäten (TdR)](https://doi.org/10.5281/zenodo.18727529)**, übergeordnetes Working Paper / overarching working paper. [GitHub](https://github.com/RaikoPulvermacher/Tensor-Realit-ten).
- **[Lokale Struktur von Raum, Gravitation, Zeit und Materie](https://github.com/RaikoPulvermacher/Lokale-Struktur-Raum-Gravitation-Zeit-Materie)**, Gesamtausgabe / extended compilation 16.12.2026, E.2–E.7 (S. 31–34): Doppelmarker und lokale Aufzeichnung / double markers and local recording. Noch keine separate DOI / no separate DOI.
- **[Plectative RGB Spatial Reconstruction](https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction)**, direktes Vorgängerprojekt / direct predecessor: Mondbeobachtung, Erhaltung der Quellen, zyklische Plektative und RGB.
- **[Tensor-Sim v1.17.1](https://doi.org/10.5281/zenodo.18301082)**, verwandtes Forschungswerkzeug / related research tool (kein Programmcode übernommen / no code reused).

## Working Papers / Preprints

- [Deutsch – Plektative RGB-Satellitennavigation (PDF)](papers/Plektative_RGB_Satellitennavigation_Working_Paper_DE.pdf)
- [English – Plectative RGB Satellite Navigation (PDF)](papers/Plectative_RGB_Satellite_Navigation_Working_Paper_EN.pdf)

Beide Manuskripte dokumentieren den ursprünglichen Stand v0.1.0–v0.2.0 einschließlich negativer Ergebnisse und Grenzen. Neuere Folgeversuche stehen separat im Entwicklungsarchiv. Nicht begutachtet, keine eigene DOI. / Both manuscripts document the original v0.1.0–v0.2.0 experiments including negative results and limitations. Later follow-up trials are archived separately. No peer review; no DOI for this manuscript.

## Experimente / Experiments

**Chronologie / Chronology:** v0.1.0 → v0.2.0 → v0.3.0 → v0.4.0 → v0.5.0 → v0.6.0 → v0.7.0 → v0.8.0 → v0.9.0 → v0.9.1 → v0.9.2. Die Working Papers beziehen sich unverändert auf v0.2.0. / The working papers continue to document v0.2.0.

| Version | Versuchsaufbau / Design | Dokumentation / Documentation |
|---|---|---|
| v0.1.0 | Physikalisch motivierte geometrische Testwelt, Auswertung ohne globale Uhr/Koordinaten; Vergleich mit anonymen Referenzorten. / Geometric synthetic test world; inference without global clock or coordinates; evaluation using anonymous reference sites. | [Bericht und Startanleitung / report and instructions](experiments/v0.1.0/README.md) |
| v0.2.0 | Symbolisches Testalphabet; keine geometrische Testwelt und globale Uhr, Empfänger-Nullpunkt. / Symbolic alphabet; no geometric test world or global clock, fixed receiver-local origin. | [Bericht und Startanleitung / report and instructions](experiments/v0.2.0/README.md) |

### v0.1.0: Ergebnisse / Results

1.296 Empfangssituationen / receiver queries; 7.776 Methodenbewertungen / method evaluations. 434 von 437 relativen Bewegungsbeobachtungen korrekt, drei offen in einem synthetischen Test. Korrekte eindeutige Referenzort-Zuordnungen: 36/36 bei 100 km und 33/36 bei 10 km Abstand unter moderaten Störungen, 0/36 bei 1 m. Keine metrische kontinuierliche Lokalisierung, kein nachgewiesener Genauigkeitsvorteil der Plektative gegenüber gewöhnlichem Zählen.

![v0.1.0 Ergebnisgrafik](experiments/v0.1.0/Plektative_RGB_Satellitennavigation_Ergebnisse.png)

[Aggregierte Ergebnisse](experiments/v0.1.0/results/Ergebnisse.json) · [CSV](experiments/v0.1.0/results/Ergebnisse.csv) · [Bewegung und Quellenwechsel](experiments/v0.1.0/results/Bewegung_und_Satellitenwechsel.json) · [Einzelergebnisse](experiments/v0.1.0/results/Einzelergebnisse.jsonl.gz) · [Marker-Rohdatenbeispiel](experiments/v0.1.0/results/Marker_Rohdaten_Beispiel.json.gz) · [Bewegungsrohdaten](experiments/v0.1.0/results/Bewegung_Rohdaten.json.gz)

### v0.2.0: Ergebnisse / Results

800 lokale Beobachtungsfenster / receiver-local observation windows, 2.400 Quellenrelationen / source relations, 513 Quellenwechsel / source changes.

| Szenario / Scenario | korrekt / correct | falsch / wrong | offen / unresolved |
|---|---:|---:|---:|
| Ideal | 480 | 0 | 0 |
| Einzelfehler / single-feature error | 480 | 0 | 0 |
| Taktabweichung / interval distortion | 480 | 0 | 0 |
| Ausfall / missing end marker | 366 | 0 | 114 |
| Korrelation / correlated faults | 334 | 146 | 0 |
| Gesamt / total | 2.140 | 146 | 114 |

[Aggregierte Ergebnisse / aggregate results](experiments/v0.2.0/results/Ergebnisse.json) · [Vollständige lokale Marker-Rohdaten / full local marker records](experiments/v0.2.0/results/Lokale_Marker_Rohdaten.jsonl.gz)

## Entwicklungsarchiv / Development archive · 17.–18.12.2026

**Aktueller getesteter Entwicklungsstand / Latest tested development snapshot: v0.9.3.** Die Nummern kennzeichnen die zeitliche Reihenfolge der Forschungsprototypen, keine formalen Software-Releases. / Version numbers identify chronological research snapshots, not formal software releases.

| Version | Folgeversuch / Follow-up | Ergebnis / Result |
|---|---|---|
| v0.3.0 | [Virtuelle Straßenfahrt / Virtual road trial](experiments/v0.3.0/README.md) | 5,22 km reale Kartenroute, drei synthetische Durchläufe zu je 41 Fenstern; v0.2 keine eindeutige Ortung, v0.1 mit zusätzlichem Referenzatlas nur eingeschränkt. / Real mapped route, synthetic signals, restricted localization with extra reference atlas. |
| v0.4.0 | [Empfängerzentrierter Umweltfluss / Receiver-centred environmental flow](experiments/v0.4.0/README.md) | 540 Versuche, 16.740 lokale Ereignisse; Empfänger konstant (0,0,0), symbolischer Umweltfluss. Zusatztest mit hypothetischen Referenzsendern; keine tatsächliche GPS-Ortung. / 540 trials, 16,740 local events; fixed receiver origin, symbolic environmental flow. Extra test with hypothetical reference transmitters; no actual GPS positioning. |
| v0.5.0 | [TdR-Fibonacci, Prim-Bündelung und plektativer Markerstream](experiments/v0.5.0/README.md) | 180 gepaarte Kanal-Durchläufe, 900 Methodenbewertungen; asynchroner Markerstream mit additiver Quellenfusion. Kein Vorteil der Prim-Bündelung bei gleicher Information nachgewiesen; keine reale Funkmessung. / 180 paired channel runs, 900 method evaluations; additive source provenance in an event stream, no exclusive benefit of prime grouping established. |
| v0.6.0 | [Straßenfahrt mit TdR-Fibonacci-Kodierung, Prim-Bündelung und plektativem Markerstream](experiments/v0.6.0/README.md) | Drei virtuelle Fahrten und Halt-Kontrolle auf der ursprünglichen 5,22-km-Kartenroute; fortlaufende synthetische Marker; keine zuverlässige Positionsbestimmung, physikalische Dichteabbildung weiterhin offen. / Three virtual drives and stationary control on the original mapped road; streaming synthetic markers; no reliable positioning. |

| v0.7.0 | [Uhrenvergleich, Doppler und hypothetische TdR-Dichtefolge](experiments/v0.7.0/README.md) | 6.559 Marker, 6.523/6.523 richtige relative Entfernungsrelationen in synthetischen Szenarien; absolute Position und Fahrzeuggeschwindigkeit nicht bestimmt. Dichtekanal künstlich kalibriert; Mehrdeutigkeitskontrollen dokumentiert. / Local clock comparison; no absolute localization or vehicle speed established. |

| v0.8.0 | [Fahrzeuggeschwindigkeit, Karte und symbolischer TdR-Signalstrom](experiments/v0.8.0/README.md) | 7 Szenarien, 31.794 Marker; idealer Kartenfortschritt bei perfekter Fahrzeugmessung konstruktionsbedingt exakt. Satellitenausfall ändert die Kartenposition nicht; unabhängige Korrektur bleibt offen. / Vehicle-sensor route following with symbolic Fibonacci propagation; no independent satellite position correction established. |

| v0.9.0 | [TensorSim-Integration, lokale Marker und Fahrzeug-/Kartenkalibrierung](experiments/v0.9.0/README.md) | Original-TensorSim-Schalenprofile, v0.8-Empfänger und separater hypothetisch kalibrierter Signalzweig. Verbesserungen unter Modellannahmen; Kontrollversuche mit konstanten Schalenkosten, Profilwechsel und Uhrenratenfehler. / Original TensorSim profiles with conditional reference-aided navigation and ablations; not physical GNSS validation. |

| v0.9.1 | [Dynamische Original-TensorSim-Integration (Standardkonfiguration)](experiments/v0.9.1/README.md) | 9 Hauptfahrten, 42.230 Marker; live native Phasebeobachtungen ohne neu erfundene physikalische Laufzeitzuordnung, originale Kegelregeln verifiziert. Position bleibt unverändert ohne definierte Signal-Messschnittstelle; separater historischer Adapter-Negativversuch. / Live native TensorSim phase observation with unmodified normal v0.8 markers and explicit missing physical measurement interface. |

| v0.9.2 | [Aktive lokale Kartenkorrektur mit empirischem Markerbandvergleich](experiments/v0.9.2/README.md) | 16 Testfahrten und 78.144 Testmarker. Bei −1 % Sensorbias in einem Modellfall 52,417 → 0,280 m Zielabweichung; Phase-blinde Kontrolle identisch, weitere Fehlfälle. Keine spezifische Genauigkeitsverbesserung durch TensorSim-Phasen belegt. / Active conditional correction, no independent phase advantage. |

Die Korrekturen der Urheberin zur Beobachterperspektive, zur kontinuierlichen Signalrezeption und zur plektativen Architektur sind Teil der [Entstehungsgeschichte](research/Entstehungsgeschichte_2026-12-17.md). Both negative and inconclusive outcomes are retained.

## Reproduzieren / Reproduce

Python 3.10+; Standardbibliothek / standard library only. Die optionale Grafik benötigt matplotlib. / The optional figure requires matplotlib.

```bash
cd experiments/v0.1.0
python test_navigation.py
python route_test.py
python plot_results.py  # optional, matplotlib required
cd ../v0.2.0
python Plektativ_RGB_Lokaler_Nullpunkt.py
```

- [Wissenschaftliche Referenzen und Abgrenzung / Scientific references](research/Wissenschaftliche_Referenzen.md)
- [Entstehungsgeschichte / Development history](research/Entstehungsgeschichte_2026-12-17.md)
- [Forschungsansatz DE](research/Forschungsansatz_DE.md)
- [Research approach EN](research/Research_Approach_EN.md)

**Grenzen / Limits:** v0.1.0 verwendet vereinfachte Geometrie und Doppler zur Erzeugung synthetischer Daten; v0.2.0 verwendet vorgegebene Symbolmuster und prüft das Protokoll, nicht elektromagnetische Physik. Weder eine unabhängige physikalische Vorhersage noch eine tatsächliche absolute Positions-, Höhen- oder Geschwindigkeitsbestimmung oder Nanometergenauigkeit wurde nachgewiesen. / v0.1.0 uses simplified geometry and Doppler to generate synthetic data; v0.2.0 uses predefined symbolic patterns and tests the protocol rather than electromagnetism. Neither version establishes independent physical predictions, actual absolute localization, altitude or speed estimation, or nanometre accuracy.

Die Forschungsidee stammt von Destiny Rai-Ko Pulvermacher. KI-Unterstützung bei Formalisierung, Implementierung, Literaturvergleich, Testausführung und Manuskript wird dokumentiert. Die ursprünglichen Versuchsstände und die neuen Folgeversuche bleiben getrennt archiviert. / Research concept by Destiny Rai-Ko Pulvermacher; AI assistance in formalization, implementation, literature comparison, testing and manuscript preparation is documented. The original tested versions and follow-up trials are archived separately.

### v0.9.3 – Direkte plektative Markerfusion

[Versuch / experiment](experiments/v0.9.3/README.md): 17.315 Marker, 478 direkt verbundene Prim-Bündel. Keine v0.9.2-Zusatzkalibrierung; Fehler bleiben sichtbar. Eigenständige metrische Satellitenkorrektur unbestimmt. / Direct joined marker bundles without additional calibration; independent satellite metric correction remains undetermined.
