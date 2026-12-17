# v0.5.0 (geplant) – Nächster Entwicklungsschritt: kontinuierlicher plektativer Signalstrom

**Forschungskonzept:** Destiny Rai-Ko Pulvermacher · 17.12.2026 · [PORL v1.0](../LICENSE)

**Status: Forschungsplan – noch nicht implementiert oder getestet.** Dieses Dokument hält den aktuellen Forschungsdialog fest, nicht ein erfolgreiches Experiment.

## Korrekturen aus dem Forschungsdialog

1. Empfänger bleibt stets eigener Nullpunkt (0,0,0). Die Umgebung verändert sich relativ zu ihm: Annäherung, Vorbeiziehen, Entfernen.
2. Kontinuierlich ausgesendete bzw. verfolgbare Funksignale nicht mit den Update-Intervallen einer Positionsausgabe verwechseln. Die vorherigen synthetischen Testfenster waren keine kontinuierliche Empfangsarchitektur.
3. Plektative RGB-Algebra soll nicht nur innerhalb einer konventionellen Architektur ein Zähler sein; die Architektur selbst soll auf lokalen, fortlaufend verknüpften Markern und der Erhaltung der Quellenbeziehungen aufbauen.
4. Herkömmliche Intervallvergleiche, Mehrheitsentscheidungen, vorgegebene Zustandsmuster und klassische Geometrie im Generator wurden als Implementierungsentscheidungen offengelegt. Die Anforderungen für den nächsten Versuch dürfen nicht stillschweigend mit diesen Annahmen gleichgesetzt werden.

## Zu prüfender Aufbau (Vorschlag, noch nicht abgestimmt)

- Ein fortlaufender, asynchroner Strom lokaler Ereignismarker pro Quelle; keine erzwungenen gemeinsamen Beobachtungsfenster oder globale Uhr im Empfänger.
- Empfangsverlauf mit erhaltenen, lokalen Zeit- und Frequenzinformationen sowie fortgesetzter Quellenidentität; kontinuierlicher physikalischer Träger und diskrete digitale Repräsentation im Rechner sind ausdrücklich zu unterscheiden.
- Plektative RGB-Komposition und Dekodierung der Ereignisketten als Auswertungsgrundlage. Welche zusätzlichen Operationen benötigt werden, muss explizit dokumentiert und gegen einfaches Zählen geprüft werden.
- Empfängerbezogene Umweltänderungen als Beobachtungen; keine vom Generator übergebene absolute Fahrzeugposition oder vorgegebene richtige Antwort. Karte ausschließlich getrennt zur Zielzuordnung bzw. externen Überprüfung, mit offengelegten Zusatzinformationen.
- Kontrollen: Quellenwechsel, fehlende Marker, korrelierte Störungen, gleiche beobachtete Markerfolgen in unterschiedlichen Situationen, Anhalten am Ziel, Richtungswechsel. Vergleich mit bisherigen Versuchen.
- Feststellen, welche Information durch die Signalhistorie eindeutig unterscheidbar ist und welche nicht. Keine Positions-, Geschwindigkeits-, Höhen- oder Nanometeraussage ohne entsprechenden unabhängigen Nachweis.

## English summary

The next proposed experiment concerns a streaming, receiver-centred plectative RGB event architecture with continuous source tracking, a receiver-local origin, and no global receiver clock. The previous window-based generators and conventional interval/voting logic are acknowledged as limitations. Any physical signal assumptions, added spatial references and comparison controls must be explicit. This is a research plan, not an implemented or validated system.
