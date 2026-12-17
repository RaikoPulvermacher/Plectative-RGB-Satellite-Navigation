# Plektative RGB-Satellitennavigation – numerisches Folgeexperiment v0.1.0

**Forschungskonzept:** Destiny Rai-Ko Pulvermacher · ORCID 0009-0003-9431-1001 · 17.12.2026  
**Lizenz:** Pulvermacher Open Research License (PORL) v1.0, siehe LICENSE.  
**Status:** Experimenteller KI-unterstützter, synthetischer Prototyp. Kein Nachweis einer physikalischen Alternativtheorie, kein einsatzfähiges Navigationssystem.

## Ausgangsfrage und Forschungslinie

Aus dem Tensor der Realitäten, der lokalen physikalischen Arbeit mit Doppelmarker-Prinzip (insbesondere E.2–E.7, S. 31–34) und dem am selben Tag entwickelten plektativen RGB-Mond-Experiment folgt die neue Frage: Kann ein Empfänger aus lokalen Sende- und Empfangsmarkern, beobachteten Frequenzänderungen und spektraler Information Navigationsbeziehungen ableiten, ohne eine globale Uhr, ein Koordinatensystem, Newtonsche Bahndynamik oder ART-/SRT-Korrekturen im Auswertungskern vorauszusetzen?

Die Autorin entwickelte im Gespräch die Verbindung mit Satelliten, Dopplerverläufen, dem Wechsel sichtbarer Satelliten und dem Ziel einer kontinuierlichen dezentralen Selbstkalibrierung. ChatGPT setzte die Konzepte in getrennte Softwarekomponenten um und führte die folgenden Tests aus. Der Fingerabdruckvergleich mit 25 anonymen Messreferenzen sowie die Bandgrenzen und synthetischen Störmodelle sind ausdrücklich zusätzliche **Versuchsentscheidungen von ChatGPT**, keine von Pulvermacher festgelegten physikalischen Gesetze.

## Start

Python 3.10+; Kern und Tests nur Python-Standardbibliothek, kein Netzwerk.

```bash
python test_navigation.py
python route_test.py
```

Der vollständige Haupttest benötigt abhängig vom Rechner einige zehn Sekunden. Die Datei results/Ergebnisse.json und die CSV enthalten sämtliche aggregierten Resultate; Einzelergebnisse.jsonl.gz enthält alle Methodenbewertungen, Marker_Rohdaten_Beispiel.json.gz ein reproduzierbares Beispiel aller Referenz- und Fahrzeugmessungen (Wahrheitsdaten separat). Bewegung_Rohdaten.json.gz dokumentiert sämtliche Beobachtungen des Fahrzeugpfadtests. Die Grafik stellt die unveränderten Ergebnisse dar.

## Trennung der Ebenen

1. **Testwelt:** test_navigation.py erzeugt 24 kinematisch vorgeschriebene Satellitenbahnen, drei Kanalgruppen R/G/B, geometrisch sichtbare Satelliten, synthetische Laufzeiten und Dopplerfrequenzen erster Ordnung sowie vereinfachten spektralen Pegel. Keine Newtonsche Bahnintegration, keine ART/SRT; klassische Geometrie und Arithmetik sind ausschließlich bei der kontrollierten synthetischen Testdatenerzeugung und nachträglichen Fehlerprüfung nötig. Ein echter Satellitenfunkkanal, Erdschwerefeld, Ionosphäre, Multipath, Hardwarefehler und Lichtentstehung nach TdR sind nicht physikalisch modelliert.
2. **Lokale Marker:** Der Sender speichert eigene Sendezeit und Sendefrequenz. Der Empfänger speichert denselben Ereignismarker mit seiner eigenen Empfangszeit, empfangener Frequenz und spektralem Pegel. Die Marker besitzen undurchsichtige IDs und einen Vorgänger; niemals kodierte Koordinaten oder Zeitwerte. Die lokalen Uhren haben unabhängige Ursprünge, optional unterschiedliche Raten. Die gespeicherten Werte werden nicht überschrieben oder durch eine gemeinsame Zeit ersetzt.
3. **Protokollvariante:** Der normale GPS-Fahrzeugempfänger sendet keine Quittung an die Satelliten. Im passiven Modus wird die lokale Empfangsbestätigung gespeichert. Im gesonderten kooperativen Modus enthält der rückkanalfähige Senderdatensatz zusätzlich die (synthetische) lokale Quittung. Diese wird als Protokollbestätigung geprüft, nicht als Entfernung verwendet. Das ist eine ehrliche Adaption des Doppelmarkers; kein behaupteter GPS-Rückkanal.
4. **Auswertungskern:** Plektativ_RGB_Navigation.py importiert lediglich dataclasses und collections. Er enthält keine Koordinaten, keine globale Uhr, keine Lichtgeschwindigkeit, keine Orbitalparameter und keine Gravitations- oder Relativitätsgleichungen. Er bildet lokale Intervalle jeweils innerhalb derselben Uhr, vergleicht kontrastierende Intervalle/Frequenzen, gruppiert Messwerte in feste ganzzahlige Bänder und zählt Deckungen. Damit ist der Kern nicht mathematisch frei im wörtlichen Sinn; er benutzt Vergleiche, einfache Zähl- und Differenzoperationen und die plektative Algebra aus dem Mond-Prototyp.
5. **Plektative Herkunft:** B = + (neutrales Multiplikationselement), G = ▼, R = ω; G·G = R, G·R = B, R·R = G. Die Multiplikation kodiert und dekodiert Quellen zyklisch. Erhaltende Addition hält die drei Kanalbeiträge getrennt. Weiß/RGB bedeutet Beiträge aus allen drei Kanalgruppen, nicht automatisch Wahrheit.
6. **Zwei Experimente:** (a) referenzfreie Bewegungsbeobachtung: prüft, ob lokale Intervall- und Frequenzkontraste eine Annäherung bzw. Entfernung konsistent anzeigen. (b) Lokalisierung: vergleicht Messspuren anonymisierter Referenzorte mit einer unabhängigen Fahrzeugmessung gleicher ausgesendeter Marker. Nur der Testtreiber kennt die reale Lage. Der Kern erzeugt eine Referenzkennung, keine XYZ-Werte; ein Fahrzeug könnte diese Kennung erst mit einer verankerten Karte in eine absolute Position umsetzen. Ohne irgendeine Ortsreferenz ist eine absolute Erdkoordinate nicht eindeutig, da relative Beobachtungen bei gemeinsamer Verschiebung des gesamten Bezugsrahmens unverändert bleiben.

## Durchgeführte Tests

Haupttest: 9 Beobachtungsfenster, 8 unabhängige Abfragen je Fenster, sechs Referenzabstände (1 m bis 100 km), drei Störstufen, sechs Auswertungsvarianten; **1.296 Empfangssituationen / 7.776 Methodenbewertungen**. Je Szenario und Abstand werden 36 Wiederholungsmessungen an Referenzorten und 36 zwischen den Orten geprüft. Referenzdaten werden in jedem Fenster neu aufgenommen, nicht aus einer früheren Umlaufbahn extrapoliert. Nicht alle Versuche sind statistisch unabhängig – sie teilen Testbahnen und dieselben Signalmodellannahmen.

Störstufen (Zeitjitter / Frequenzfehler / Pegelrauschen / Uhrenratenfehler / Paketverlust):
- ideal: 0 / 0 / 0 / 0 / 0;
- moderate: 3 ns / 0,25 Hz / 0,08 dB / ±0,002 ppm / 3 %;
- stress: 30 ns / 3 Hz / 0,5 dB / ±0,05 ppm / 15 %.

Diese Werte sind gewählte Sensitivitätsszenarien, keine behaupteten Spezifikationen existierender Satelliten. Bandgrenzen: 100 ns Intervallkontrast, 0,8 Hz Frequenzkontrast, 0,1 dB Spektralpegel, 0,5 Hz Frequenztrend. Sie wurden vor der Testausführung für diesen Prototyp festgelegt.

### Ergebnis A: Relative Bewegung ohne Referenzatlas

Ein zusammenhängender langsamer Testweg über 80 km in 17 Fenstern; kontinuierlicher Wechsel sichtbarer Satelliten. Die Wahrheit wird nachträglich aus der vorgeschriebenen Testbewegung geprüft.

| Störung | Quellenbeobachtungen | Richtige Entscheidungen | Falsche Entscheidungen | Offen | Neu hinzukommende/wegfallende Quellen |
|---|---:|---:|---:|---:|---:|
| ideal | 150 | 149 | 0 | 1 | 21 / 23 |
| moderat | 148 | 147 | 0 | 1 | 23 / 25 |
| stark | 139 | 138 | 0 | 1 | 28 / 30 |

Das ist ein Konsistenztest zweier synthetischer Messgrößen, die aus derselben vorgegebenen Bewegung generiert wurden. Keine unabhängige physikalische Validierung. Die neu/wegfallenden Quellen erfassen sowohl geometrische Sichtwechsel als auch fehlende auswertbare Markerpaare. Das Fahrzeug wird während kurzer Messfenster als näherungsweise ortsfest behandelt; zwischen den Fenstern wird es verschoben.

### Ergebnis B: Wiedererkennung eines Referenzortes

Korrekt **und eindeutig** zugeordnete Referenzorte von 36 Versuchen je Abstand (keine erzwungene Entscheidung bei nominellem Gleichstand):

| Abstand | ideal | moderat | stark |
|---|---:|---:|---:|
| 100 km | 36/36 | 36/36 | 6/36 |
| 10 km | 36/36 | 33/36 | 3/36 |
| 1 km | 36/36 | 8/36 | 2/36 |
| 100 m | 16/36 | 1/36 | 1/36 |
| 10 m | 0/36 | 0/36 | 1/36 |
| 1 m | 0/36 | 0/36 | 2/36 |

Ideal: Bei 1 m und 10 m waren alle 36 Abfragen mehrdeutig; die korrekte Kennung lag stets in der Kandidatenmenge. Moderat: Bei 1 m waren 32 Abfragen eindeutig, aber **alle 32 falsch**; vier mehrdeutig. Ein eindeutiger Maximalwert ist also keine Garantie für richtige Position. Auch bei mäßigen Störungen muss ein späteres Verfahren unsichere Zuordnungen toleranzgerecht ablehnen statt falscher Sicherheit auszugeben.

Zwischen den Referenzorten: Bei moderater Störung und 10 km Referenzabstand fand der Test den nächstgelegenen Referenzort 17/36-mal eindeutig; bei eindeutigen Antworten betrug der mittlere metrische Fehler 8.359,26 m. Das ist keine kontinuierliche Positionsermittlung.

### Kontrollversuche

Moderat, 10 km: RGB mit allen Merkmalen 33/36, Frequenzmerkmale allein 33/36, Markerintervall allein 16/36, R allein 24/36. Bei 1 km lagen die Frequenzmerkmale allein mit 13/36 vor der Gesamtfusion (8/36). Die vollständige Kombination verbessert die Genauigkeit also **nicht automatisch**; ungünstig gewählte Gruppen/Bandgrenzen können Leistung verschlechtern.

Die klassische Zählkontrolle liefert exakt dieselben Rangfolgen wie der plektative Kern; die plektative Darstellung erhält die dreigliedrige Herkunft, weist aber in dieser Implementierung noch keinen zusätzlichen Genauigkeitsvorteil nach. Sechs automatische Prüfungen bestanden: Ursprungsverschiebungen der Uhren/Rückwärtsreihenfolge/identische Duplikate, fehlende Signale, passive versus aktive Quittung, kooperativer Rückkanal, widersprüchliches Duplikat und Gleichheit der Zählkontrolle. **Keine erfolgreiche Nanometerlokalisierung.** Auch eine globale laufende Selbstkalibrierung wurde nicht validiert; die Referenzspuren werden im Stub fortlaufend bereitgestellt und nicht aus unabhängigen Messungen vorhergesagt.

## Wissenschaftlicher Vergleich und Quellen

Die folgenden Quellen motivieren Vergleichsversuche; ihr Code wurde nicht übernommen. Die öffentlich zugänglichen Texte/Abstracts wurden ausgewertet; die vollständigen nicht frei verfügbaren Konferenzpublikationen wurden nicht beschafft.

1. Pulvermacher, R. (2026), Tensor der Realitäten: *Fundament der Natur – Eine Bottom-Up-Beschreibung der Realität*, https://doi.org/10.5281/zenodo.18727529, https://github.com/RaikoPulvermacher/Tensor-Realit-ten (Fliestext, Methodik).
2. Pulvermacher, D. R.-K., *Lokale Struktur von Raum, Gravitation, Zeit und Materie*, Gesamtausgabe 16.12.2026, E.2–E.7, S. 31–34. Noch keine separate DOI; https://github.com/RaikoPulvermacher/Lokale-Struktur-Raum-Gravitation-Zeit-Materie.
3. Pulvermacher, D. R.-K., *Plektative RGB-Informationsfusion*, 17.12.2026, Working Paper v0.1.0, https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction.
4. Pulvermacher, R., *Tensor-Sim v1.17.1*, https://doi.org/10.5281/zenodo.18301082 (verwandtes Forschungswerkzeug, kein Programmcode übernommen).
5. Pulvermacher, R., *PORL v1.0*, https://doi.org/10.5281/zenodo.18757232.
6. MathBeast, im Dialog bereitgestelltes Bild, Rechenregel ▼·▼=ω; Dave Pearson, Pleccative documentation, https://pleccative.davep.dev/; die erhaltende Addition stammt aus dem älteren RGB-Prototyp, nicht aus einer standardisierten pleccativen Arithmetik.
7. Mortlock, T., Kassas, Z. M. (2021), *Assessing Machine Learning for LEO Satellite Orbit Determination in Simultaneous Tracking and Navigation*. https://ece.osu.edu/sites/default/files/2022-09/Assessing_machine_learning_for_LEO_satellite_orbit_determination_in_simultaneous_tracking_and_navigation.pdf (STAN verwendet Zustandsmodelle, Messungen und neuronales Zeitreihenmodell; hier keine Übernahme).
8. Morales, J., Khalife, J., Kassas, Z. M. (2019), *Simultaneous tracking of orbcomm LEO satellites and inertial navigation system aiding using Doppler measurements*. https://doi.org/10.1109/vtcspring.2019.8746485 (reales UAV-Experiment).
9. Kozhaya, S., Saroufim, J., Kassas, Z. M. (2024). *Starlink for PNT: A Trick or a Treat?* https://doi.org/10.33012/2024.19943 (experimentell 2 m 3D-Positionsfehler bei 20 s und durchschnittlich drei aktiven Satelliten; echtes Funksignal, nicht mit unserem Stub gleichzusetzen).
10. Wolf et al. (2020). *Communication and Ranging System for the Kepler Laboratory Demonstration*. https://doi.org/10.33012/2020.17615, https://elib.dlr.de/143038/ (100 µm Größenordnung der Pseudostreckenmessung im optischen Labor, gemeinsame Zeitreferenz).
11. Sun et al. (2022). *Inter-satellite time synchronization and ranging link assignment for autonomous navigation satellite constellations*. https://doi.org/10.1016/j.asr.2021.12.039 (BeiDou-Inter-Satelliten-Verbindungen; gemeinsame Zeit und Bahnbestimmung).
12. *Joint Timekeeping of Navigation Satellite Constellation with Inter-Satellite Links* (2020). https://pmc.ncbi.nlm.nih.gov/articles/PMC7038415/ (kollektive Zeitreferenz im Gegensatz zum Bewahren unabhängiger lokaler Zeiten).
13. *Survey on positioning technology based on signal of opportunity from low earth orbit* (2025). https://doi.org/10.3389/fphy.2025.1592447 (Uhren-Offset versus Drift, Doppler).
14. Max-Planck-Institut für Gravitationsphysik, *Satellitengravimetrie – GRACE Follow-On*, https://www.aei.mpg.de/gracefo (Nanometerauflösung bei relativen Laser-Abstandsänderungen, nicht der absoluten GPS-Position).
15. DLR, *OpSTAR*, https://www.dlr.de/de/kn/forschung-transfer/projekte/opstar-optical-synchronized-time-and-ranging (Konzept/Orbit-Demonstration optischer Zeit- und Entfernungsübertragung).

## Nächste falsifizierbare Schritte

Keine Referenzortsauflösung vortäuschen: zunächst mit Messdaten realer Satelliten vergleichen; Messfingerabdruckkern gegen STAN und Doppler-Baselines prüfen; statt feste Toleranzen zu unterschreiten ein Unsicherheits- und Ablehnungsprotokoll definieren. Für absolute Navigation die minimal notwendige externe Ortsverankerung offen spezifizieren. Dann driftende Uhren, unabhängige Oszillatoren, Atmosphäre, hardwarebedingte Verzögerungen, Mehrweg und kontinuierliche Fahrzeugbewegung testen. Ein gezielter Nanometerschritt erfordert eine Messkette und Wahrheitsreferenz mit nachvollziehbarem Auflösungsbudget; 1-m-Testabstände belegen keine Nanometerfähigkeit.
