# Betriebsanleitung und Abnahmenachweise (wächst mit jedem PR)

## Architektur und Dienste
Noch nicht implementiert. Diagramm, Dienstversionen und Netzwerkports in Phase 2–5 ergänzen.

## Setup / Start / Stopp
Nach Implementierung mit reproduzierbaren Schritten und erwarteten Ausgaben ergänzen.

## Wartung / Updates / Rollback
Versionen pinnen. Vor Updates Snapshot/Backup; Änderungen und Rückfallweg dokumentieren.

## Backup und Wiederherstellung
Speicherorte, Mediensicherung, PostgreSQL-Dump, OIDC-/Proxy-Konfiguration, Aufbewahrung und externes Ziel festhalten. Restore nur in separater Testumgebung.

## Prüfprotokoll
Pro Phase Datum, Owner, Reviewer, Test, Ergebnis und GitHub-PR-Link eintragen.

## Phase 02 – Vorbereitung von Immich und PostgreSQL

### Unsere Serverumgebung

Wir verwenden die Hochschul-VM `netsysman6` mit Ubuntu 26.04.1 LTS,
4 vCPU, Docker 29.10.1 und Docker Compose v5.8.1.

Bei der Infrastrukturprüfung standen uns 3,3 GiB RAM und
38 GiB freier Speicherplatz zur Verfügung. Nach dem Download
der Container-Images waren noch etwa 35 GiB frei.

Eine Erweiterung des Arbeitsspeichers haben wir bei angefragt.

### Unsere Containerarchitektur

Wir haben folgende Dienste vorbereitet:

| Dienst | Konfiguration |
| --- | --- |
| Immich Server | v3.4.3, lokal auf 127.0.0.1:2283 |
| PostgreSQL | Immich-PostgreSQL-Image mit VectorChord |
| Valkey | Version 9 |

Unsere aktive Konfiguration liegt unter `/opt/immich`.
Die versionierten Konfigurationsdateien verwalten wir unter `config/`.

Wir speichern Medien unter `/srv/immich/library` und planen
für PostgreSQL das persistente Docker-Volume `immich_postgres_data`.

Unsere echte `.env` mit dem Datenbankpasswort liegt ausschließlich
unter `/opt/immich` und wird nicht in Git gespeichert.

### Bisherige Prüfungen

Wir haben Docker und Docker Compose erfolgreich geprüft.
Unsere Compose-Konfiguration wurde ohne Fehler validiert.
Die Images für Immich, PostgreSQL und Valkey wurden heruntergeladen.

Die Container wurden noch nicht gestartet. Deshalb stehen
Funktionstests, Uploads und Neustarttests weiterhin aus.

### Offene Voraussetzungen

- Wir warten auf die Rückmeldung zur RAM-Erweiterung.
- Wir müssen das HTTPS-Zugriffsmodell mit Moritz klären.
- Wir müssen bestätigen, ob der separate PostgreSQL-Container
  die Anforderung an eine externe Datenbank erfüllt.
- Wir benötigen ein Backup-Ziel außerhalb unserer VM.

### Prüfung der Medienverzeichnisrechte

Wir haben das Medienverzeichnis `/srv/immich/library`
auf unserem lokalen ext4-Dateisystem überprüft.

Das Verzeichnis gehört `root:root` und besitzt die Rechte `755`.

Mit einem temporären Container auf Basis des Immich-Images
`v3.4.3` haben wir den Schreibzugriff getestet.

Der Testcontainer lief mit UID 0 (root).
Das Erstellen und anschließende Entfernen einer Testdatei
war erfolgreich.

Nach dem Test waren keine Container mehr vorhanden.

Der Test bestätigt den Schreibzugriff als root, jedoch
keinen Betrieb mit eingeschränkten Benutzerrechten.
Eine weitere Rechteprüfung erfolgt bei der Inbetriebnahme.

### Healthchecks und Startabhängigkeiten

Wir verwenden die vorhandenen Healthchecks unserer Dienste:

- Immich Server: `immich-healthcheck` aus dem Container-Image.
- PostgreSQL: `/usr/local/bin/healthcheck.sh` aus dem Container-Image.
- Valkey: `redis-cli ping` mit Prüfung auf `PONG`.

Die Healthcheck-Definitionen haben wir anhand der
Container-Images und der Compose-Konfiguration überprüft.

In unserer Compose-Datei verwenden wir für PostgreSQL und
Valkey `depends_on` mit `condition: service_healthy`.
Dadurch wartet Compose beim Start von Immich auf die
Bereitschaft der beiden Dienste.

Die Konfiguration wurde erfolgreich validiert.
Die tatsächlichen Healthcheck-Ergebnisse im laufenden
Betrieb müssen wir nach der Inbetriebnahme noch prüfen.
