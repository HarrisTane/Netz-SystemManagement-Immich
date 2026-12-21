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

Nach der Vorbereitung haben wir alle drei Container erfolgreich
gestartet. Die Funktionstests sowie die Container- und VM-Neustarttests
wurden am 21.12.2026 erfolgreich durchgeführt. Die Ergebnisse sind
im Abschnitt „Phase 02 – Inbetriebnahme und Funktionstests“ dokumentiert.

### Infrastrukturentscheidungen und offene Anforderungen

- Die RAM-Erweiterung auf 8 GB wurde von Moritz bestätigt und umgesetzt.
- Ein öffentlicher Zugriff ist nicht vorgesehen. Die interne Erreichbarkeit
  über Hochschulnetz beziehungsweise VPN wurde bestätigt.
- Die konkrete Umsetzung der ursprünglichen HTTPS-Anforderung bleibt
  für Phase 03 zu klären.
- Wir müssen bestätigen, ob der separate PostgreSQL-Container
  die Anforderung an eine externe Datenbank erfüllt.
- Für Phase 06 stellt die Hochschule eine separate Backup-VM bereit.
  Die konkrete Einrichtung erfolgt anhand der Moodle-Anleitung.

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
Nach der Inbetriebnahme haben wir die Healthchecks aller drei
Container erfolgreich geprüft. Immich, PostgreSQL und Valkey erreichten
den Status `healthy`. Dies wurde auch nach dem vollständigen
VM-Neustart bestätigt.

## Phase 02 – Inbetriebnahme und Funktionstests

### Infrastrukturfreigabe

Moritz Freund hat uns die RAM-Erweiterung auf 8 GB bestätigt.
Auf unserer VM stehen 7,25 GiB nutzbarer Arbeitsspeicher
zur Verfügung.

Der Dienst ist ausschließlich für den internen Zugriff
über das Hochschulnetz beziehungsweise VPN vorgesehen.
Ein öffentlicher HTTPS-Zugang ist laut Moritz nicht vorgesehen.

Die Domain `groupf.informatik.hs-fulda.de` ist über den
internen NetLab-DNS auflösbar. Bei Bedarf ist auf dem
Client ein manueller DNS-Override erforderlich.

Für die spätere Datensicherung stellt die Hochschule
eine separate Backup-VM bereit. Die Anleitung liegt in Moodle.

### Erfolgreiche Inbetriebnahme

Am 21.12.2026 haben wir Immich v3.4.3 mit PostgreSQL
und Valkey erfolgreich gestartet.

Alle drei Container erreichten den Status `healthy`.
Die Immich-Weboberfläche antwortete mit HTTP 200.

PostgreSQL akzeptierte Verbindungen und Valkey
antwortete auf `redis-cli ping` mit `PONG`.

### Funktionstests

Wir haben folgende Funktionen erfolgreich getestet:

- Administratorregistrierung und Anmeldung
- Foto-Upload
- Anzeige des hochgeladenen Fotos
- Foto-Download
- Speicherung der Originaldatei im Medienverzeichnis
- Erstellung von Vorschaubildern

### Persistenz und Neustartverhalten

Wir haben zunächst alle drei Container kontrolliert
neu gestartet und anschließend die gesamte VM neu gestartet.

Docker und alle drei Container starteten nach dem
VM-Neustart automatisch.

Alle Healthchecks erreichten erneut den Status `healthy`.
Die Immich-Weboberfläche war wieder erreichbar.

Unsere Testdatei `Kuchen.jpg` blieb unverändert.
Die SHA-256-Prüfsumme war vor und nach den Neustarts identisch.

Auch nach dem VM-Neustart war das Foto weiterhin
in der Immich-Weboberfläche sichtbar.

### Noch offene Punkte

- Die Vorgabe zur externen PostgreSQL-Datenbank
  muss abschließend mit Moritz geklärt werden.
- Die Dokumentation und Abnahmekriterien müssen
  gemeinsam überprüft werden.
- Der abschließende Pull Request benötigt ein Review.
