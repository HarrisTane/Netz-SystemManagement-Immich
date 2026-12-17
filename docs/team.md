
# Zusammenarbeit

Wir arbeiten die Phasen in der festgelegten Reihenfolge ab und dokumentieren unsere Änderungen über GitHub-Issues und Pull Requests.

## Aufgabenverteilung

| Phase | Schwerpunkt | Umsetzung | Review |
|---|---|---|---|
| 01 | Repository und Zusammenarbeit | Harris | Hassan |
| 02 | Immich und PostgreSQL | Hassan | Harris |
| 03 | Domain, Reverse Proxy und HTTPS | Harris | Hassan |
| 04 | Authentifizierung und Hardening | Hassan | Harris |
| 05 | Monitoring und Observability | Harris | Hassan |
| 06 | Backup und Wiederherstellung | Hassan | Harris |
| 07 | Gesamtabnahme und Dokumentation | Beide | Gegenseitig |

Die Zuordnung legt die Hauptverantwortung fest. Bei Bedarf teilen wir einzelne Aufgaben innerhalb einer Phase auf. Beide müssen die eingesetzten Komponenten verstehen und die eigenen Ergebnisse erklären können.

## Arbeitsweise

1. **Issue:** Vor jeder Phase halten wir Aufgaben, Verantwortlichkeiten und Abnahmekriterien in einem GitHub-Issue fest.
2. **Implementierung:** Wir arbeiten auf Feature-Branches nach dem Muster `feat/phase-NR-aktueller-phasenname`.
3. **Prüfung:** Der Bearbeiter testet seine Änderungen und dokumentiert die Ergebnisse.
4. **Review:** Die andere Person prüft den Pull Request. Erst nach Freigabe und erfolgreichen Checks wird nach `main` gemergt.


## Abschluss einer Phase

Eine Phase gilt als abgeschlossen, wenn die vereinbarten Funktionen umgesetzt, die Ergebnisse geprüft und die notwendigen Konfigurationen dokumentiert wurden. Der zugehörige Pull Request muss freigegeben und in `main` integriert sein.

## Projektabgabe

Für die Abgabe dokumentieren wir nachvollziehbar, wer welche Komponenten eingerichtet und getestet hat.

