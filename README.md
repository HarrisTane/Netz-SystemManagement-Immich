
# Immich – Netz- & Systemmanagement

**Self-hosted Foto- und Videoverwaltung auf einer Linux-VM**

Im Rahmen des Moduls *Netz- & Systemmanagement* an der Hochschule Fulda (WiSe 2026/27) setzen wir eine selbst gehostete Immich-Instanz um.

Unser Ziel ist es, Immich auf der bereitgestellten Hochschul-VM zu installieren und sicher zu betreiben. Dabei kümmern wir uns nicht nur um die Anwendung selbst, sondern auch um die Netzwerkanbindung, Authentifizierung, Systemabsicherung, Überwachung und Datensicherung.

Wir dokumentieren unsere Konfigurationen, technischen Entscheidungen und Testergebnisse während der Umsetzung, sodass wir den Dienst später nachvollziehbar warten und wiederherstellen können.

**Projektteam:** Harris und Hassan  
**Aktueller Stand:** Phase 02 in `main` integriert. Caddy läuft auf der VM. Die Abnahme von Phase 03 steht noch aus.

## 1. Projektziele

Mit unserem Projekt wollen wir folgende Anforderungen umsetzen:

- **Immich:** Wir betreiben eine eigene Foto- und Videoverwaltung.
- **Datenbank:** Wir verwenden PostgreSQL als separaten Datenbankdienst.
- **Netzwerk:** Caddy soll Anfragen aus dem Hochschulnetz bzw. VPN an Immich weiterleiten.
- **Authentifizierung:** Wir binden einen externen Authentication Provider an.
- **Sicherheit:** Wir sichern unsere VM und den Dienst unter anderem mit Fail2Ban ab.
- **Monitoring:** Wir überwachen die Erreichbarkeit und Ressourcen unserer Dienste.
- **Observability:** Wir erfassen Logs und Metriken, um Fehler untersuchen zu können.
- **Backup:** Wir automatisieren unsere Datensicherung und testen die Wiederherstellung.

Die verbindlichen Anforderungen und unsere geplanten Nachweise halten wir in [requirements.md](docs/requirements.md) fest.

## 2. Technologieübersicht

Für unsere Umsetzung planen wir folgende Technologien:

| Bereich | Technologie | Status |
| --- | --- | --- |
| Betriebssystem | Ubuntu 26.04.1 LTS | Vorhanden |
| Containerisierung | Docker und Docker Compose | Installiert und geprüft |
| Anwendung | Immich v3.4.3 | In Betrieb, healthy |
| Datenbank | PostgreSQL mit VectorChord | In Betrieb, healthy |
| Cache | Valkey 9 | In Betrieb, healthy |
| Reverse Proxy | Caddy 2.11.9 | Lokal auf der VM getestet |
| Authentication Provider | Authelia (OIDC) | Geplant |
| Hardening | Fail2Ban und Firewall | Offen |
| Monitoring | Prometheus, Node Exporter und Blackbox Exporter | Auf der VM getestet |
| Observability | Grafana und Loki | Live-Logs in Loki bestätigt |
| Backup | Automatisierte Sicherung und Restore | Offen |

Die endgültige Konfiguration unserer Begleitdienste legen wir unter Berücksichtigung der verfügbaren VM-Ressourcen fest.

## 3. Implementierungsphasen

Wir teilen unsere Umsetzung in sieben Phasen auf. Jede Phase bearbeiten wir über einen eigenen Feature-Branch und schließen sie erst nach erfolgreicher Prüfung und Integration in `main` ab.

| Phase | Schwerpunkt | Status |
| --- | --- | --- |
| 01 | Repository und Zusammenarbeit | Abgeschlossen |
| 02 | Immich und PostgreSQL | Im Review (PR #4) |
| 03 | Interne Domain und Caddy (HTTP) | In Bearbeitung |
| 04 | Authentifizierung und Hardening | Geplant |
| 05 | Monitoring und Observability | In Arbeit |
| 06 | Backup und Wiederherstellung | Geplant |
| 07 | Gesamtabnahme und Dokumentation | Geplant |

### Phase 01 – Repository und Zusammenarbeit

- Wir richten unser GitHub-Repository mit einem geschützten `main`-Branch ein.
- Wir legen unsere Repository-Struktur und Branch-Konventionen fest.
- Wir dokumentieren unsere Aufgabenverteilung und den Review-Prozess.
- **Abschluss:** Unsere Projektstruktur und Zusammenarbeit sind dokumentiert, geprüft und über einen Pull Request in `main` integriert.

### Phase 02 – Immich und PostgreSQL

- Wir installieren Docker und Docker Compose auf unserer Hochschul-VM.
- Wir konfigurieren Immich, PostgreSQL und Valkey.
- Wir richten die persistente Speicherung unserer Daten ein.
- **Abschluss:** Wir können Fotos hochladen, anzeigen und herunterladen. Unsere Daten bleiben nach einem Neustart erhalten.

### Phase 03 – Interne Domain und Caddy (HTTP)

- Wir richten unsere Domain und die DNS-Auflösung ein.
- Wir konfigurieren Caddy als Reverse Proxy.
- Gemäß der Rückmeldung vom 21.12.2026 (siehe [Issue #5](https://github.com/HarrisTane/Netz-SystemManagement-Immich/issues/5)) verwenden wir im NetLab HTTP ohne öffentliche Freigabe und ohne TLS.
- **Abschluss:** Über `http://groupf.informatik.hs-fulda.de` funktionieren Aufruf, Upload und Download im internen Netz.

### Phase 04 – Authentifizierung und Hardening

- Wir binden einen externen Authentication Provider an Immich an.
- Wir sichern unsere SSH-Zugänge, Firewall und Zugriffsrechte ab.
- Wir richten Fail2Ban ein und überprüfen dessen Funktion.
- **Abschluss:** Unsere Anmeldung funktioniert über den Authentication Provider und wir haben die Schutzmaßnahmen erfolgreich getestet.

### Phase 05 – Monitoring und Observability

- Wir überwachen die Verfügbarkeit von Immich und unseren Begleitdiensten.
- Wir erfassen relevante Systemmetriken und Logs.
- Wir untersuchen einen kontrolliert ausgelösten Dienstausfall.
- **Abschluss:** Wir erkennen Ausfälle und können deren Ursachen anhand unserer Monitoring- und Observability-Daten nachvollziehen.

### Phase 06 – Backup und Wiederherstellung

- Wir sichern unsere PostgreSQL-Datenbank, Mediendateien und Konfigurationen.
- Wir automatisieren die Backups und legen Aufbewahrungsregeln fest.
- Wir testen die Wiederherstellung unserer Daten in einer separaten Testumgebung.
- **Abschluss:** Wir haben eine erfolgreiche Wiederherstellung durchgeführt und dokumentiert.

### Phase 07 – Gesamtabnahme und Dokumentation

- Wir prüfen sämtliche Anforderungen der Lehrveranstaltung anhand unserer Testergebnisse.
- Wir vervollständigen unsere Betriebsanleitung, Konfigurationen und KI-Nutzungsdokumentation.
- Wir bereiten gemeinsam unsere Projektpräsentation und die anschließende Fragerunde vor.
- **Abschluss:** Wir haben alle Anforderungen nachgewiesen und unsere Projektabgabe vollständig vorbereitet.

## 4. Unsere Serverumgebung

Für unser Projekt verwenden wir die von der Hochschule bereitgestellte Linux-VM `netsysman6`.

Unsere bisherigen Prüfungen haben folgende Systeminformationen ergeben:

| Ressource | Aktueller Stand |
| --- | --- |
| Betriebssystem | Ubuntu 26.04.1 LTS |
| Architektur | x86_64 |
| CPU | 4 vCPU |
| RAM | 7,25 GiB (8 GB zugewiesen) |
| Swap | 3,8 GiB |
| Virtuelle Festplatte | 100 GiB |
| Root-Dateisystem | ca. 48 GiB |
| Freier Speicher | ca. 38 GiB |
| Docker | 29.10.1; Compose v5.8.1 |

Nach der RAM-Erweiterung haben wir Immich, PostgreSQL und Valkey erfolgreich in Betrieb genommen. Alle drei Container erreichen den Status `healthy`. Upload, Anzeige und Download eines Testfotos sowie Container- und VM-Neustart wurden erfolgreich getestet. Die Ergebnisse dokumentieren wir in [operations.md](docs/operations.md).

## 5. Repository-Struktur

Wir halten unsere Repository-Struktur möglichst übersichtlich und erweitern sie nur, wenn wir zusätzliche Dateien tatsächlich benötigen.

```text
Netz-SystemManagement-Immich/
├── .github/       # GitHub Actions und Zusammenarbeit
├── config/        # Konfigurationen unserer Dienste
├── docs/          # Projekt- und Betriebsdokumentation
├── .gitignore
├── README.md
└── ai-usage.md
```

Alle von uns erstellten Konfigurationsdateien legen wir für die Projektabgabe unter `config/` ab.

## 6. Unsere Zusammenarbeit

Wir setzen das Projekt gemeinsam als Zweierteam um.

Für jede Phase legen wir fest, wer die Umsetzung koordiniert, welche Aufgaben wir übernehmen und wer den Pull Request prüft.

Wir verwenden dafür folgenden GitHub-Workflow:

1. Wir erstellen ein Issue mit den Aufgaben und Abnahmekriterien.
2. Wir arbeiten in einem Feature-Branch nach dem Muster `feat/phase-NR-aktueller-phasenname`.
3. Wir dokumentieren unsere Änderungen und die durchgeführten Tests.
4. Wir erstellen einen Pull Request und lassen die Änderungen durch das jeweils andere Teammitglied prüfen.
5. Nach erfolgreicher Prüfung übernehmen wir die Änderungen in `main`.

Unsere genaue Aufgabenverteilung dokumentieren wir in [team.md](docs/team.md).

## 7. Unsere Dokumentation

Wir pflegen unsere technische Dokumentation während der gesamten Implementierung.

| Dokument | Inhalt |
| --- | --- |
| [Anforderungen](docs/requirements.md) | Vorgaben der Lehrveranstaltung und Abnahmekriterien |
| [Betriebsdokumentation](docs/operations.md) | Installation, Betrieb, Wartung und Wiederherstellung |
| [Monitoring und Observability](docs/phase05.md) | Betrieb, Fehlerdiagnose und Ausfalltest |
| [Zusammenarbeit](docs/team.md) | Verantwortlichkeiten und GitHub-Workflow |
| [KI-Nutzung](ai-usage.md) | Eingesetzte KI-Werkzeuge und Verwendungszwecke |

Wir ergänzen die Dokumentation schrittweise und halten unsere tatsächlichen Konfigurationen sowie die Ergebnisse der durchgeführten Tests fest.
