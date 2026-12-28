# Verbindliche Abnahmekriterien (Quelle: Vorlesungsskripte 01–07)

Für jeden Eintrag: **Nachweis + Testdatum + Bearbeiter + Reviewer** im PR oder der Betriebsdokumentation hinterlegen.

| Kriterium | Konkreter Nachweis | Status |
|---|---|---|
| Immich mit Dozent abgestimmt | Genehmigung in Moodle/Email | offen |
| VM und Architektur | OS/RAM/CPU/Volumes/Netze und Begründung zur Machbarkeit | offen |
| Domain + Reverse Proxy | NetLab-DNS, interner HTTP-Aufruf auf Port 80, Proxy → Backend, Header und falscher Host (Ausnahme vom 21.12.2026 laut Issue #5: kein HTTPS) | offen |
| Externe PostgreSQL-Datenbank | eigener Dienst, ohne öffentlichen Port, Verbindungstest mit Immich | offen |
| Authentication Provider | OIDC-Login/Logout im Browser und App, dokumentierter Schutz der Adminoberflächen | offen |
| Fail2Ban + Hardening | Logfilter-Test und tatsächlicher Ban; SSH, Rechte, Firewall, Docker-Port-Audit | offen |
| Monitoring | unabhängiger interner HTTP-Check, Host-Metriken, Erreichbarkeits-/Ausfalltest | [VM-Test bestanden](phase05.md), unabhängiger Domaincheck offen |
| Observability | strukturierte/abfragbare Logs, Fehler zeitlich zuordnen und Diagnose zeigen | [Testlogs ausgewertet](phase05.md), laufende Caddy-Anbindung offen |
| Automatisches Backup | Sicherungsumfang, Intervall, Aufbewahrung, getrenntes Ziel und Fehlererkennung | offen |
| Restore-Test | DB + Originalmedien + Konfiguration auf Testumgebung wiederhergestellt | offen |
| Wartbarkeit | Start/Stopp, Neustart, Update, Rollback erklärt und geprüft | offen |
| Dokumentation | PDF min. 5 Seiten (Skript 01: 5–10), Architektur, Setup, Betrieb, Wartung, Backup | offen |
| Abgabe | ZIP per Moodle, Konfigurationen unter `config/`, separate `ai-usage.md` | offen |
| Teamleistung | abgegrenzte Zuständigkeiten, PR-/Review-Historie, gleichwertige Redeanteile | offen |
| Präsentation/Fragen | Skript 02: 15 ± 1 Minuten, ~10 Minuten Fachfragen; Termin in Moodle verifizieren | offen |

Hinweis: Skript 01 nennt 20 Minuten Präsentation; Skript 02 nennt 15 ± 1 Minuten. Skript 02 zeigt bei Februar-Terminen offenbar das falsche Jahr (2026), Skript 01 nennt Abgabe 28.02.2027. Dozenten-/Moodle-Bestätigung einholen.

Fachliche Schwerpunkte weiterer Vorlesungen:
- Skript 03: DNS → TCP → HTTP-Host → Caddy → Backend aus dem Hochschulnetz prüfen.
- Skript 04: Black-Box- vs. White-Box-Checks; Monitoring und Alarmierung unterscheiden; Ausfall/Recovery testen.
- Skript 05: Metriken, Logs, Traces konzeptionell unterscheiden; nachvollziehbare Log-Diagnose.
- Skript 06: Reverse Proxy, Authelia, Fail2Ban, Least Privilege, echte Client-IP und nicht exponierte DB-Ports.
- Skript 07: 3-2-1, unabhängiger Backup-Speicher, RPO/RTO, Retention und echter Restore-Test.
