# Entstehungsgeschichte / Development history
**Destiny Rai-Ko Pulvermacher** · 17.12.2026 · [PORL v1.0](../LICENSE)

Rekonstruierte Chronologie des Forschungsdialogs, keine wörtliche Transkription und keine erfundenen sekundengenauen Zeitstempel.

| Schritt | Entwicklung am 17.12.2026 |
|---|---|
| Ausgangsprojekt | Die plektative RGB-Raumrekonstruktion wurde auf Basis des TdR, des Mondbeispiels und des Doppelmarkers bereits als eigener Prototyp veröffentlicht. |
| Satellitenidee | Pulvermacher fragte, ob die Methode theoretisch Navigation und Steuerung von GPS-Satelliten neu organisieren kann. |
| Lokale Uhr | Die Urheberin stellte heraus, dass Sender und Empfänger unabhängige lokale Zeiten und das gleiche Markerprotokoll verwenden sollen. Der Marker soll die lokale physikalische Information tragen, nicht nur eine Ereignis-ID. |
| Navigationshypothese | Die Urheberin schlug fortlaufenden Informationsabgleich anstelle periodischer zentraler Rekalibrierung und Nanometerpositionsgenauigkeit als zu prüfendes Ziel vor. |
| Frequenz und Quellenwechsel | Sie verband die lokalen Sende- und Empfangsmarker mit Frequenzdichte, Horizont und Wechsel der sichtbaren Satelliten. |
| Vergleichsforschung | Auf ihre Bitte wurden STAN, Doppler-basierte Starlink-Navigation, BeiDou-Inter-Satelliten-Verbindungen, DLR Kepler/OpSTAR und GRACE Follow-On recherchiert. Die ähnlichen Teilmethoden sind keine Bestätigung der konkreten Kombination. |
| v0.1.0 | ChatGPT entwickelte und testete einen geometrischen synthetischen Generator mit getrenntem Auswertungskern, Messfingerabdrücken und Vergleichsvarianten. Ergebnis: 1.296 Empfangssituationen, 7.776 Variantenbewertungen; Bewegungstest 434/437 korrekte, 3 offene Relationen. Positionsbestimmung feinster Abstände gelang nicht. |
| Einwand | Pulvermacher fragte, ob auch in der Testdatenerzeugung globale Zeit und klassische Geometrie verwendet wurden. Das wurde ausdrücklich bestätigt. |
| Lokaler Nullpunkt | Die Urheberin gab den Empfänger als eigenen Nullpunkt (0,0,0) vor und stellte die Frage nach Geschwindigkeit und Höhe aus lokalen Informationen. |
| v0.2.0 | ChatGPT ersetzte die geometrische Welt durch ein symbolisches Testalphabet mit lokalen Zählern und Quellenwechseln. 800 Fenster, 2.400 Beziehungen, 513 Quellenwechsel. Ergebnisse einschließlich 146 falscher und 114 offener Entscheidungen dokumentiert; metrische Höhe/Geschwindigkeit nicht ableitbar ohne physikalischen Messbezug. |
| Eigenes Repository | Nach Diskussion entschieden wir, die Satellitennavigation getrennt von der Mond-Raumrekonstruktion zu führen, unter PORL. Beide Prototypen bleiben als dokumentierte Entwicklungsstufen erhalten. |

**Urheberschaft und Arbeitsteilung:** Die Forschungsfragen, das lokale Nullpunktprinzip, die Verbindung von RGB, Signalen und Doppelmarkern sowie die Bezüge zum TdR stammen von Pulvermacher. ChatGPT implementierte die numerischen beziehungsweise symbolischen Tests, wählte Testparameter, dokumentierte Ergebnisse und recherchierte Vergleichsarbeiten. Es ist kein unabhängiger Zeuge außerhalb des Dialogs und kein menschlicher Mitautor. Eigenschaften der Testgeneratoren sind dokumentierte Implementierungsentscheidungen, keine von der Autorin nachgewiesenen Naturgesetze.

**English summary:** The project emerged directly from the plectative lunar-observation prototype. The author proposed satellite navigation based on local clock records, double markers, spectra and continuous changes of visible sources, then challenged the geometric test generator and specified the receiver-local origin. v0.1.0 evaluates synthetic geometric observations; v0.2.0 removes geometric generation entirely and tests symbolic protocol relations. Both versions are preserved, including failed cases. The new repository separates this research question from the spatial reconstruction project while retaining the TdR lineage.
