# Forschungsansatz – plektative Satellitennavigation
**Destiny Rai-Ko Pulvermacher** · 17.12.2026 · [PORL v1.0](../LICENSE)

## Frage
Welche Navigationsinformation lässt sich aus lokalen Markerbeziehungen, Frequenzverläufen, spektralen Merkmalen und einer plektativen RGB-Quellenstruktur gewinnen, ohne eine globale Uhr oder eine geometrische Raumdarstellung im Auswertungskern vorzugeben?

## Methodische Abfolge
1. Sender und Empfänger erfassen eigene lokale Aufzeichnungen. Identische Ereignis-IDs verknüpfen die Spuren, ohne Gleichzeitigkeit zu behaupten.
2. Empfangsfrequenz, Pegel und lokale Markerintervalle werden mit der Sendespur verglichen. Empfänger-Nullpunkt in v0.2.0: (0,0,0).
3. Plektative Multiplikation kodiert und dekodiert Quellen zyklisch (B=+, G=▼, R=ω); die erhaltende Addition hält Beiträge getrennt.
4. Eine relative Quellbewegung darf nicht ohne weitere Information als Eigenbewegung des Autos interpretiert werden. Quellenwechsel sind explizite Ereignisse.
5. Passive Empfangsbestätigung und aktive Rückkanalquittung werden unterschieden. Herkömmlicher GPS-Rundfunk besitzt keinen Rückkanal zum Satelliten.

## Prüfstände
v0.1.0 erzeugt Daten mit vereinfachter klassischer Geometrie, vorgeschriebener Bahn und Dopplermodell; der Kern erhält keine Koordinaten oder globale Zeit. v0.2.0 beseitigt die geometrische Testdatenerzeugung vollständig, setzt stattdessen symbolische Testmuster voraus. Beide prüfen Informationsverarbeitung, nicht die tatsächliche GPS-Physik.

Jede Behauptung über metrische Geschwindigkeit, Höhe, absolute Position oder Nanometerauflösung erfordert eine unabhängige physikalische Referenz und reale Messdaten. Ein lokaler Nullpunkt allein stellt keine solche Referenz bereit. Kein Vorrang der plektativen Addition über die einfache Zählkontrolle ist bislang nachgewiesen. Die Daten und negativen Ergebnisse sind vollständig nachvollziehbar.

## Nächster Versuch
Erfassung tatsächlicher lokaler Satellitensignale einschließlich unsynchronisierter Uhrspuren, Marker/Zeitstempel, Frequenz, Phase, spektraler Merkmale und unabhängig erfasster Fahrzeuggeschwindigkeit/Höhe als Validierungsdaten. Vergleich mit etablierten Doppler-/STAN-Verfahren, Robustheit gegen Drift, Atmosphäre, Mehrweg und korrelierte Fehler. Keine globale Uhr soll als Eingabe im neuen Kern vorgegeben werden.
