# v0.8.0 – Fahrzeuggeschwindigkeit, Kartenfortschreibung und symbolischer TdR-Markerstrom
**18.12.2026 · Forschungskonzept: Destiny Rai-Ko Pulvermacher · PORL v1.0**

## Fragestellung und Änderung gegenüber v0.7.0

Pulvermacher ergänzte den lokalen Uhrenvergleich durch die kontinuierliche Fahrzeuggeschwindigkeitsinformation und eine bereits bekannte Navigationskarte. Der Empfänger bleibt für sich (0,0,0); die relative Bewegung soll mit den unabhängigen Satellitenmarkern und dem Kartenbezug zusammengeführt werden. Sie beanstandete ausdrücklich, dass der frühere Signalgenerator weiterhin konventionelle physikalische Formeln verwendete.

## Versuch

- **[vehicle_receiver.py](vehicle_receiver.py):** Empfänger mit lokaler Geschwindigkeit pro nomineller Sekunde (mm je Takt), unabhängigen Quellenidentitäten und lokalen Sende-/Empfangsmarkern. Fortschreibung des Kartenfortschritts durch Addition. Keine geometrische Positionsgleichung, keine Ephemeriden, Winkel, Lichtgeschwindigkeit, Gravitations- oder relativistische Gleichungen und keine globale Uhr.
- **[vehicle_trial.py](vehicle_trial.py):** separater symbolischer Simulator. Die zuvor bekannte reale Kartenroute Rathaus Bad Brückenau–Oberleichtersbach liefert ausschließlich ihre Länge (5.222,582 m). Startbezug und vorwärts befahrene Route werden vorausgesetzt; keine Straßengeometrie, kein eigenständiger Abbiegevorgang oder Pfadsuche. Ein vereinfachter Fahrtregler wählt je lokalem Sekundenintervall einen Wegschritt aus dem geschätzten Restweg, wechselt die simulierte Geschwindigkeit und hält zwischendurch 20 s an. Der Regler kennt nicht den tatsächlichen Streckenfortschritt; das Fahrzeugmodell ist keine reale Fahrzeugdynamik. Relative Positionen jenseits des Ziels werden als Fortsetzung der Weglänge behandelt.
- **Symbolischer Signalkanal:** zwölf Quellen, vier pro RGB-Kanal. Jede Quelle ist eine äußere Einheit mit privatem Uhrenursprung. Bei der angenommenen relativen Bewegung ändern sich abstrakte Ausbreitungsbudgets. Die Ausbreitungszeit entsteht als Summe der durchlaufenen Fibonacci-Schichten und Restschicht in willkürlichen Ticks; aufeinanderfolgende Ankunftsabstände ergeben eine zeitliche Verdichtungs-/Streckungsbeobachtung. Es gibt keinen konventionellen Doppler- oder metrischen Entfernungsrechner. Der Simulator hat einen internen Ereignisscheduler, jedoch keine synchronisierte globale Uhr als Eingang des Empfängers. Die symbolischen Marker sind keine realen Funkträgerphasen. Diese Schichtbreiten und angenommenen Kopplungen sind Prüfannahmen des Implementierers, keine abgeleiteten oder bereits bestätigten physikalischen TdR-Gesetze. Die Modellbeobachtung ist die Markerabstandsänderung, nicht eine unabhängige Messung des HF-Trägers; deshalb wird sie nicht als beobachtete physikalische Blau-/Rotverschiebung ausgegeben.
- **Plektative Verarbeitung:** vollständiges Journal der empfangenen Marker, additive RGB-Quellenrelationen, Prim-Bündelung (1,1,2,3,5,7,...). Die RGB-Relationen sind weiterhin Quellenzuordnungen und keine metrisch kalibrierten Raumachsen. Keine Multiplikation in der Empfängerfusion. Der extern simulierte Geschwindigkeitssensor darf Messabweichungen haben; der Empfänger erhält ausschließlich seine gemeldeten Geschwindigkeitswerte und die lokalen Signalmarker.
- **Kontrollen:** mit/ohne sämtliche Satellitenmarker bei identischem Geschwindigkeitssensor, falscher Startanker und Stillstand. Der Empfänger erhält keine wahre Position, keine Entfernungs-/Wahrheitslabels und keine von einer verborgenen Karte erzeugte Zuordnung der Signale. Unvalidierte Positionskorrekturen werden nicht erfunden.

## Resultate

| Szenario | Lokale Fahrzeugtakte | Empfangene Marker | Tatsächliche Zielabweichung beim gemeldeten Erreichen |
|---|---:|---:|---:|
| Ideal | 457 | 5484 | 0,000 m |
| Moderat (+0,2 % Geschwindigkeitsbias, ±70 mm je Takt) | 458 | 5218 | −10,936 m |
| Moderat, vollständiger Satellitenausfall | 458 | 0 | −10,936 m |
| +1 % Geschwindigkeitsbias, ±70 mm je Takt | 454 | 5173 | −52,382 m |
| −1 % Geschwindigkeitsbias, ±70 mm je Takt | 466 | 5309 | +52,417 m |
| Falscher Startanker (tatsächlich +150 m) | 457 | 5484 | +150,000 m |
| Halt-Kontrolle | 450 | 5126 | kein Ziel erreicht; Fahrt = 0 m |

Gesamt: **31.794 Marker**. Die idealisierte Fahrzeugmessung mit richtigem Kartenanker und bekanntem Weg liefert konstruktionsbedingt exakten Fortschritt; kein satellitengestützter Präzisionsnachweis. Ein negativer Wert bezeichnet ein Anhalten vor, ein positiver ein Anhalten hinter dem tatsächlichen Ziel. Alle empfangenen Ereignisse bleiben im Journal erhalten; fehlende Übertragungen werden nicht rekonstruiert.

**Ablation:** Mit 5.218 Satellitenmarkern und ohne einen einzigen Satellitenmarker ergibt sich im gepaarten moderaten Versuch exakt dieselbe Zielabweichung von −10,936 m und derselbe mittlere absolute Fortschrittsfehler von 5,294 m. Die Satelliten liefern eine separat erhaltene relative Signalbeobachtung, jedoch keine unabhängig validierte metrische Korrektur. Das ist der zentrale noch ungelöste Teil dieser Implementierung.

**Mehrdeutigkeitskontrolle:** Zwei simulierte Fahrten mit unveränderten Geschwindigkeits- und vollständigen Markereingaben, aber um 150 m abweichender tatsächlicher Startposition, führen zu identischen Empfängerausgaben. Die tatsächlichen Zielabweichungen sind 0 m bzw. +150 m. Das ist eine Eigenschaft des unkalibrierten symbolischen Kanalmodells, nicht die Behauptung, reale GPS-Signale seien in beiden Situationen gleich.

## Reproduktion

Python 3.10+, Standardbibliothek:
```bash
python vehicle_trial.py
```

[Aggregierte Ergebnisse](results/Ergebnisse.json), [vollständiges Laufprotokoll](results/run.log), einzelne Fahrzeug- und Markerdatensätze der sieben Szenarien in [results/](results/). Die Fahrtdatensätze enthalten getrennte Evaluator-Wahrheitswerte; sie sind keine Eingabe des Empfängers. Ältere Module werden nur als additive Abhängigkeiten importiert; der Einstieg ist vehicle_trial.py.

**Stand:** Rechenarchitektur mit lokalem Nullpunkt, Karte, unabhängigen Geschwindigkeitssensoraufzeichnungen, symbolischen Fibonacci-Signalpfaden und additiver RGB-/Prim-Struktur getestet. Keine physikalische Funkvalidierung. Keine unabhängige Ortung, tatsächliche Straßenführung oder Nanometergenauigkeit nachgewiesen. Die noch fehlende Beziehung zwischen dauerhaftem Signalempfang bzw. lokalen Signalmerkmalen und einer unabhängig messbaren Kartenkorrektur ist als offene Forschungsfrage dokumentiert.

## English summary
This receiver-local route-following prototype introduces independently reported vehicle speed, a known route-length/start anchor and a symbolic additive Fibonacci propagation channel without conventional orbital, light-speed, Doppler, Newtonian or relativistic equations. The controller follows the estimated remaining path, including a simulated halt. Across seven scenarios, 31,794 satellite markers were archived using additive plectative RGB and prime-sized groups. Ideal speed reports give exact progress by construction. A matched moderate-sensor-error blackout control produces exactly the same −10.936 m arrival error with 5,218 markers as with none; the satellite observations have not yet been associated with independently calibrated map corrections. This is a symbolic protocol experiment, not real GNSS, physical RF validation or autonomous road driving.

## Forschungsgrundlagen / Research lineage
- [Tensor der Realitäten, DOI 10.5281/zenodo.18727529](https://doi.org/10.5281/zenodo.18727529)
- [Lokale Struktur von Raum, Gravitation, Zeit und Materie](https://github.com/RaikoPulvermacher/Lokale-Struktur-Raum-Gravitation-Zeit-Materie), unveröffentlichtes Manuskript, 16.12.2026, E.2–E.7 (Doppelmarker und lokale Aufzeichnung).
- [Plectative RGB Spatial Reconstruction](https://github.com/RaikoPulvermacher/Plectative-RGB-Spatial-Reconstruction)
- [Vergleichsarbeiten und Referenzen](../../research/Wissenschaftliche_Referenzen.md)
