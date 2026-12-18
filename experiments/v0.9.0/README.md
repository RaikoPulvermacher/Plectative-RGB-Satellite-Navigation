# v0.9.0 – TensorSim × plektative RGB-Satellitennavigation
**18.12.2026 · Forschungskonzept: Destiny Rai-Ko Pulvermacher · PORL v1.0**

## Integration
Die Urheberin stellte ihren Originalcode TensorSim (Datei tensor_sim_v117-1-2(1).py, interne Versionsangabe 1.17) zur Verfügung und bat, alle in v0.8.0 erreichten Komponenten zu verbinden. Ihre Quelldatei bleibt unverändert. Der neue Adapter [tensor_profiles.py](tensor_profiles.py) führt sie direkt aus. Die [originalen berechneten Schalentabellen](tensor_profiles.json) werden für die reproduzierbare Navigation mitgeliefert; der Originalcode selbst wird nicht erneut veröffentlicht. Die SHA-256-Prüfsumme der verwendeten Quelldatei steht im Profil. Für die Regeneration sind NumPy, pandas, matplotlib und die unveränderte Originaldatei nötig. Der Navigationstest mit den archivierten Profilen läuft mit der Python-Standardbibliothek.

TensorSim erzeugte zwei Schalenprofile mit je 241 Schalen: linear belegt (1.881 Knoten, 16 Interaktionen: 8 merge, 7 absorb, 1 repel) und Beta-Belegung (911 Knoten, 9 Interaktionen: 2 merge, 2 absorb, 5 repel). Für beide Profile waren alle Tick-, Schalen- und Interaktionswerte mit und ohne x/y/z-Ausgabe identisch. TensorSim verwendet intern skalare radiale Schalenparameter, Potenzen und Multiplikation; es ist nicht mathematisch voraussetzungsfrei. Die kosmologische Mpc-Skala wurde **nicht** auf die Straßenroute umgerechnet.

## Architektur und neue Prüfannahmen
- [vehicle_receiver.py](vehicle_receiver.py) ist die unveränderte v0.8.0-Verarbeitung: lokaler Ursprung (0,0,0), die lokale Fahrzeuggeschwindigkeit pro Sekunde, additive Kartenfortschreibung, Doppelmarker, Empfangsreihenfolge, plektative RGB-Quellenprovenienz und Prim-Bündelung (1,1,2,3,5,7,...).
- [tensor_navigation.py](tensor_navigation.py) erzeugt die symbolischen Ausbreitungszeiten: Fibonacci-Stufenbreiten aus 1,1,2,3,5,...; pro durchlaufenem Segment additive positive Tick-Kosten aus den tatsächlichen TensorSim-Schalenwerten fill, alpha, omega_eff, trichter_depth, drift_ticks und Betrag des Cone-Phasenstoßes. Die Quantisierung und Kopplung sind neue, explizite Modellierungsannahmen von ChatGPT. Sie stellen **keine physikalisch hergeleitete Dichte- oder Signallaufzeitgleichung** dar. Die Original-Phasenwerte sind nicht selbst gemessene Signallaufzeiten. Die Schalentabellen werden als statisches Profil verwendet, nicht während der Fahrt durch TensorSim fortlaufend neu berechnet. Der interne Ereignisscheduler ist keine gemeinsame Uhr im Empfänger. Keine Newtonsche Bahndynamik, ART/SRT, Winkel, x/y/z oder konventionelle Dopplerformel im neuen Navigationsverfahren. Es sind lokale Zeitmarkerdifferenzen, keine HF-Trägermessungen.
- **Unkalibrierter Hauptzweig:** Weiterführung von v0.8.0 ohne zusätzliche Positionsreferenz. Die Signalmarker werden verarbeitet, aber keine unabhängige metrische Position wird vorgetäuscht.
- **Kalibrierter Vergleichszweig (zusätzliche Infrastruktur):** Eine stationäre synthetische Referenz am bekannten Kartenstart registriert dieselben Broadcast-Identitäten mit einer eigenen Uhr. Der Generator nimmt einen gemeinsam durchlaufenen Quellpfad und einen lageabhängigen lokalen Pfad an. Eine separate synthetische Vermessung an 548 bekannten Kartenstellen liefert pro Quelle lokale Differenzsignaturen. Keine tatsächliche GNSS-Referenzstation, kein reales Messarchiv. Der Empfänger verwendet ausschließlich die lokalen Zeitmarker, die über ihre ID zugeordneten Referenzmarker und die vorab vermessenen Kartenband-Templates, keine tatsächliche Position oder globale Uhr als Eingang. Feste Uhrenursprünge fallen beim gepaarten Differenzvergleich heraus; ungleiche Uhrenraten nicht.
- Die Zuordnung bewertet additive absolute Tickabweichungen pro Quelle; mindestens sechs Quellen mit allen RGB-Kanälen, eindeutiges bestes Band und maximal acht Ticks Abweichung im Mittel. Bei nicht auflösbarer Zuordnung bleibt der zuvor fortgeschriebene Fahrzeugwert. Aufgelöste 10-m-Bänder begrenzen den Schätzwert; liegt er darin, bleibt er unverändert. Das erlaubt kleinere Endfehler als 10 m in bestimmten Fahrten, belegt aber keine satellitengestützte Sub-Band-Auflösung. Die 10-m-Rasterung und die Zuordnung von Kartenbewegung zu Pfadsegmenten sind explizite Simulator-Kalibrierungen, nicht aus TdR abgeleitet.
- **Abschaltungen:** kompletter Satellitenausfall; unkalibrierter vs. kalibrierter Empfang; falscher Startanker; verändertes tatsächliches TensorSim-Profil bei unverändertem Kalibrieratlas; abweichende Empfänger-Uhrrate; Stillstand; konstante Schalenkosten (10 Ticks) und zusätzlich mittlere pro-Quelle Signalreaktion angeglichene konstante Kosten. Dies trennt den Einfluss der Kalibrierung, Signalstärke und Schalenvariation, soweit das symbolische Modell es erlaubt.

## Hauptversuch
Vorgegebene Route Rathaus Bad Brückenau–Oberleichtersbach, 5.222,582 m. Vorwärtsfahrender vereinfachter Rückkopplungsregler wie v0.8.0, kein reales Fahrzeugmodell. Unabhängige Fahrtgeschwindigkeitssensoren mit reproduzierbarem Bias/Rauschen. Die Position jenseits des Ziels wird als hypothetische Fortsetzung der Weglänge behandelt; keine eigenständige Straßenwahl.

| Versuch | Zielabweichung beim gemeldeten Erreichen |
|---|---:|
| Ideal ohne Referenz | 0,000 m |
| Moderat ohne Referenz | −10,936 m |
| Moderat komplett ohne Satelliten | −10,936 m |
| Moderat mit Referenzkalibrierung | −1,915 m |
| +1 % Geschwindigkeitsbias ohne Referenz | −52,382 m |
| +1 % mit Referenzkalibrierung | −2,291 m |
| −1 % ohne Referenz | +52,417 m |
| −1 % mit Referenzkalibrierung | +0,187 m |
| Falscher Anfangsanker +150 m | +150,000 m |
| Halt-Kontrolle | 0 m Bewegung; kein Ziel erreicht |
| Geändertes TensorSim-Profil | −52,382 m |
| Abweichende Empfänger-Uhrrate | −52,382 m |
| Konstante 10-Tick-Schalenkosten +1 % | −2,291 m |

Konstante Schalenkosten liefern im moderaten Hauptversuch dieselbe Verbesserung wie der variable TensorSim-Adapter; der Erfolg alleine belegt keinen spezifischen Vorteil von TensorSim, Fibonacci, RGB oder Prim-Bündelung. Die eigentliche Verbesserung beruht auf der zusätzlich angenommenen modellinternen Kartenkalibrierung und Referenzinformation. Beim Profilwechsel waren nur 2 von 454 Ausgaben aufgelöst, beim Uhrenratenunterschied nur 6 von 454. In beiden Fällen wurden keine Kartenkorrekturen ausgeführt. Beim falschen Startanker wurden 6 Ausgaben aufgelöst, aber keines dieser Bänder enthielt die tatsächliche Kartenposition; die Zielabweichung blieb 150 m. Das zeigt, warum auch ein aufgelöstes Band keine unabhängige Gewissheit über Position darstellt.


Der skalengemittelte konstante Kontrollkanal ergibt ebenfalls -2.291 m Zielabweichung bei +1 %. Hauptversuche: 14 Szenarien, 68,559 mobile Satellitenmarker.

## Robustheitsvergleich (48 zusätzliche Fahrten)

[robustness.py](robustness.py) verwendet acht unabhängige Rausch-Seeds, zwei Störstufen und drei Signalpfadvarianten mit jeweils eigener vorab kalibrierter Referenzkarte. Fahrzeugbias +1 %, ±70 mm je Fahrzeugtakt; moderat 5 % Verluste je Link und ±2 symbolische Ticks Empfangsjitter, stark 25 % Verluste je Link und ±8 Ticks. Identische Eingangsparameter (außer Modell) je Paar.

| Bedingung | Modell | Mittlere absolute Zielabweichung (m) | Korrekte aufgelöste Bänder / aufgelöste Bänder |
|---|---|---:|---:|
| moderate | tensor | 2.449 | 3653/3653 |
| moderate | flat | 2.449 | 3653/3653 |
| moderate | scale_matched | 2.449 | 3653/3653 |
| stress | tensor | 2.797 | 1440/1440 |
| stress | flat | 3.297 | 1294/1627 |
| stress | scale_matched | 2.797 | 1440/1440 |

Die TensorSim-Variante ist unter starken Störungen besser als die schwächer skalierte 10-Tick-Konstante. **Dieser Vorteil verschwindet vollständig**, wenn konstante Schalenkosten dieselbe mittlere Antwortstärke je Quelle erhalten. Die acht Testpaare der stärkeren Bedingung liefern dann dieselben Positionsergebnisse. Es wurde somit kein eigenständiger Vorteil der variierenden TensorSim-Schalenstruktur in diesen Tests nachgewiesen. Die korrigierten Fehler sind Ergebnisse einer hypothetischen kalibrierten 10-m-Signal-Karten-Zuordnung, keine gemessenen realen GNSS-Fehler.

Zusätzliche Fahrten: 224,358 mobile Marker (aggregierte Ergebnisse; vollständige Einzelmarker nur für Hauptversuche archiviert). Gesamt: 292,917 verarbeitete mobile Marker in 62 Haupt-/Kontrollfahrten. Keine statistische Generalisierbarkeitsgarantie; Flach- und Tensor-Kanäle sind Varianten desselben hypothetischen Modellrahmens.

## Reproduktion

Python 3.10+:

```bash
# Mitgelieferte Original-TensorSim-Ausgabetabelle verwenden
python tensor_navigation.py
python robustness.py
# Optional: Tabelle aus der unveränderten Original-Quelldatei regenerieren
python tensor_profiles.py /pfad/zur/originalen/TensorSim-Datei.py
```

[Ergebnisse der Hauptfahrten](results/Ergebnisse.json) · [Robustheitsergebnisse](results/Robustness.json) · [Laufprotokoll](results/run.log) · [TensorSim-Profilprotokoll](results/tensor_profile_run.log) · [Robustheitsprotokoll](results/robustness_run.log) · [Rohdaten, Kartenreferenzen und Kontrollatlanten](results/). Die Rohdaten der Hauptversuche enthalten die empfangenen Mobil- und (soweit zugelassen) Referenzmarker; Fahrtdatensätze enthalten getrennte Evaluator-Wahrheitswerte.

## English summary
The original TensorSim v1.17 program was executed with and without Cartesian output. Its actual shell table is used by a **new hypothetical** additive Fibonacci propagation adapter, with a v0.8 local receiver and independent vehicle speed. An additional synthetic fixed reference receiver and independently simulated 10-m map survey enable conditional correction: +1% speed bias yields a 2.291 m early stop instead of 52.382 m, and −1% yields a 0.187 m late stop instead of 52.417 m. These results depend on a calibrated shared-path model and known start, not a physical TdR propagation law. Forty-eight repeated comparisons show that a signal-strength-matched constant-cost control performs identically to the variable TensorSim model. No independently verified GNSS capability or nanometre-level accuracy has been established.

## Forschungsgrundlagen / Research lineage
- [Tensor der Realitäten, DOI 10.5281/zenodo.18727529](https://doi.org/10.5281/zenodo.18727529)
- [Tensor-Sim v1.17.1, DOI 10.5281/zenodo.18301082](https://doi.org/10.5281/zenodo.18301082) (relevant published related work; the exact file used locally has internal version 1.17 and a separately recorded SHA-256).
- [Lokale Struktur von Raum, Gravitation, Zeit und Materie](https://github.com/RaikoPulvermacher/Lokale-Struktur-Raum-Gravitation-Zeit-Materie), unveröffentlichtes Manuskript, 16.12.2026, E.2–E.7 (Doppelmarker und lokale Aufzeichnung).
- [Plectative RGB Spatial Reconstruction](https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction)
- [Vergleichsarbeiten und Referenzen](../../research/Wissenschaftliche_Referenzen.md)
