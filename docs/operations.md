# Betriebsanleitung für Immich auf netsysman6

## Betrieb der bestehenden Installation

Die aktive Compose-Datei liegt unter `/opt/immich/compose.yaml`.
Die zugehörige `.env` bleibt auf der VM (Modus `600`).
Die Vorlage `config/.env.example` enthält keine produktiven Zugangsdaten.

Auf der VM im Verzeichnis `/opt/immich` arbeiten.
Vor dem Start die Konfiguration mit `sudo docker compose config --quiet`
prüfen. Bei einem Fehler zuerst die Meldung prüfen und den Start abbrechen.

| Aufgabe | Befehl auf der VM | Erwartetes Ergebnis |
| --- | --- | --- |
| Dienste starten | `sudo docker compose up -d` | Compose startet Immich, sobald PostgreSQL und Valkey bereit sind. |
| Status prüfen | `sudo docker compose ps` | Alle drei Dienste melden nach dem Start `healthy`. |
| API prüfen | `curl -fsS http://127.0.0.1:2283/api/server/ping` | `{"res":"pong"}` |
| Dienste bei geplanter Wartung anhalten | `sudo docker compose stop` | Die Container bleiben erhalten. Immich ist vorübergehend nicht erreichbar. |
| Nach der Wartung starten | `sudo docker compose start` | Anschließend Status und API erneut prüfen. |

Für den Browserzugriff über das Hochschul-VPN auf dem **Client** einen
SSH-Tunnel öffnen und das Terminal während der Sitzung offen lassen.

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:12283:127.0.0.1:2283 newspring@10.33.18.206
```

Der Befehl verwendet Hassans SSH-Konto. Andere Teammitglieder setzen ihren
eigenen Benutzernamen ein. Im Browser `http://127.0.0.1:12283/auth/login`
aufrufen. Nach der Abmeldung den Tunnel mit `Ctrl+C` schließen.

## Wartung und Datensicherung

Vor einem Update die verwendeten Images und die Compose-Version festhalten.
Datenbank, Medien und Konfiguration gemeinsam sichern. Bei einer
Datenbankmigration vorab klären, wie sich der gesicherte Stand wiederherstellen
lässt. Automatische Sicherungen und ein separater Wiederherstellungstest sind
für Phase 06 vorgesehen.

## Phase 02 – Vorbereitung von Immich und PostgreSQL

### Unsere Serverumgebung

Wir verwenden die Hochschul-VM `netsysman6` mit Ubuntu 26.04.1 LTS,
4 vCPU, Docker 29.10.1 und Docker Compose v5.8.1.

Bei der Infrastrukturprüfung standen uns 3,3 GiB RAM und
38 GiB freier Speicherplatz zur Verfügung. Nach dem Download
der Container-Images waren noch etwa 35 GiB frei.

Die Hochschule hat den Arbeitsspeicher inzwischen auf 8 GB erweitert.

### Unsere Containerarchitektur

Wir haben folgende Dienste vorbereitet:

| Dienst | Konfiguration |
| --- | --- |
| Immich Server | v3.4.3, lokal auf 127.0.0.1:2283 |
| PostgreSQL | Immich-PostgreSQL-Image mit VectorChord |
| Valkey | Version 9 |

Unsere aktive Konfiguration liegt unter `/opt/immich`.
Die versionierten Konfigurationsdateien verwalten wir unter `config/`.

Wir speichern Medien unter `/srv/immich/library` und verwenden
für PostgreSQL das Docker-Volume `immich_immich_postgres_data`.
Im Compose-Netz `immich_default` erreicht Immich die Dienste über
`database:5432` und `redis:6379`. Beide haben keine Host-Portfreigabe.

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
- Laut [Issue #5](https://github.com/HarrisTane/Netz-SystemManagement-Immich/issues/5) ist für Phase 03 internes HTTP über Caddy vorgesehen.
- Die externe Datenbank ist laut Projektfolie eine Wahloption. Ob der
  separate Container auf derselben VM dafür zählt, ist noch offen.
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
Die Prüfung der Leserechte ist unten im Review dokumentiert.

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

### Inbetriebnahme durch Harris am 21.12.2026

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

## Unabhängige Prüfung durch Hassan am 24.12.2026

[Review zu PR #4](https://github.com/HarrisTane/Netz-SystemManagement-Immich/pull/4#pullrequestreview-6499962308) · Stand `362b4dc`

Die SHA-256-Prüfsummen von `config/compose.yaml` im PR und
`/opt/immich/compose.yaml` auf der VM stimmten überein.
Die Compose-Validierung auf der VM war erfolgreich.

| Dienst | Ergebnis | RAM bei der zweiten Messung | CPU |
| --- | --- | ---: | ---: |
| Immich v3.4.3 | Loginseite HTTP 200, API-Ping erfolgreich | 918,2 MiB | 0,33 % |
| PostgreSQL 14.19 | SQL-Abfrage erfolgreich, VectorChord 0.4.3 | 196,2 MiB | 0,00 % |
| Valkey 9.1.2 | PONG | 35,98 MiB | 0,49 % |

Die Werte sind eine Momentaufnahme aus `docker stats --no-stream`.
Alle drei Container waren `healthy`. Die jeweils letzten fünf Healthchecks
lieferten Exit-Code 0. Für die Datenbankprüfung verwenden wir
`sudo docker exec immich_postgres pg_isready -U postgres -d immich`,
damit der Test die richtige Datenbankrolle nutzt.

Über den SSH-Tunnel war die Loginseite erreichbar. Ohne Anmeldung
antwortete `/api/users/me` mit HTTP 401. Die Mounts für Medien und
PostgreSQL waren vorhanden. Hassan hat die Neustarttests von Harris
nicht wiederholt.

### Zugriff auf die Mediendateien am 27.12.2026

Am 24.12. meldete `find -readable` für den Benutzer `newspring` ohne sudo
12 lesbare Dateien. Am 27.12. waren es vor der Änderung 15.

Hassan hat auf `netsysman6` mit `sudo chmod 750 /srv/immich` nur die Rechte
des übergeordneten Verzeichnisses von `755` auf `750` geändert.
Eigentümer und Gruppe bleiben `root:root`. Das eingebundene Verzeichnis
`/srv/immich/library` behält den Modus `755`.

Danach meldete `find` für `newspring` ohne sudo „Permission denied“.
Mit sudo waren weiterhin 15 Dateien vorhanden. Im Container bestätigten
`test -r`, `test -w` und `test -x` die Zugriffsrechte auf `/data`.
Alle drei Container meldeten `healthy`. Die Immich-API antwortete mit
`{"res":"pong"}`. Einen Upload haben wir bei dieser Prüfung nicht durchgeführt.

### Stand nach dem Review von Phase 02

- Für die unabhängige Prüfung von Anmeldung, Upload, Download und
  Abmeldung fehlt noch ein Testkonto.
- Am 27.12.2026 hat Hassan die Compose-Prüfung mit einer temporären
  Kopie der `.env.example` lokal erfolgreich getestet (`d57db1d`).
  GitHub Actions bestätigte die Korrektur im Lauf Validate #5 für PR #4.

## Phase 03 – Interner Zugriff über Caddy

Hassan übernimmt die Umsetzung, Harris das Review ([Issue #5](https://github.com/HarrisTane/Netz-SystemManagement-Immich/issues/5)).
Gemäß der dort dokumentierten Rückmeldung vom 21.12.2026 bleibt Immich
im NetLab. HTTP verschlüsselt Anmeldedaten nicht. Für die Administration
verwenden wir den SSH-Tunnel aus Phase 02. Für HTTP-Tests nur ein
Testkonto und unkritische Bilder verwenden.

### Vorprüfung am 27. und 28.12.2026

Auf dem Mac lief die Route zur VM über das Hochschul-VPN. Beide regulären
VPN-Resolver meldeten NXDOMAIN. Der NetLab-Resolver 10.33.16.100 lieferte
für `groupf.informatik.hs-fulda.de` die Adresse `10.33.18.206`.
Nach dem Eintrag `nameserver 10.33.16.100` in
`/etc/resolver/groupf.informatik.hs-fulda.de` bestätigte
`dscacheutil -q host -a name groupf.informatik.hs-fulda.de` die Adresse.

Hassan testete Caddy 2.11.9 in einem separaten Compose-Projekt unter
`/opt/immich-test` auf der VM. Nur für diesen Test war Caddy direkt an
`immich_default` angeschlossen. Der Host-Port war `127.0.0.1:18080`.

| Prüfung | Beobachtung |
| --- | --- |
| Compose und Caddyfile | Beide Konfigurationen gültig |
| Backend | Beide Docker-Aliase zeigten auf 172.18.0.4. Der direkte Aufruf aus Caddy lieferte HTTP 200. |
| Proxy | Startseite und Loginseite 200, API-Ping 200 mit pong, ohne Anmeldung auf /api/users/me 401 |
| Falscher Host | invalid.example lieferte 404 |
| Neustart nur von Caddy | Danach wieder 200 mit pong. Alle drei bisherigen Dienste blieben healthy. |
| Browser | Loginseite in Chrome über SSH-Tunnel und lokale Namenszuordnung auf Port 18080 sichtbar |
| Ressourcen | Momentaufnahme: 10,16 MiB RAM, 0,00 % CPU für Caddy |
| Zugriffsprotokoll | JSON mit Host, Status und Dauer. 172.18.0.1 war das Docker-Gateway. Die VPN-Client-IP ist noch offen. |

### Forwarded-Header am 28.12.2026 (B6, Hassan)

In einem isolierten Container mit demselben Caddy-Image ersetzte ein
Testdienst auf Port 8081 den Immich-Backenddienst. Eine normale Anfrage
und eine mit vorgegebenen X-Forwarded-Werten ergaben jeweils HTTP 200.

| Header | Vorgabe im zweiten Aufruf | Empfang am Testdienst bei beiden Aufrufen |
| --- | --- | --- |
| Host | groupf.informatik.hs-fulda.de | groupf.informatik.hs-fulda.de |
| X-Forwarded-For | 192.0.2.123 | 127.0.0.1 |
| X-Forwarded-Proto | https | http |
| X-Forwarded-Host | invalid.example | groupf.informatik.hs-fulda.de |

Caddy übernahm keinen der drei manipulierten Werte. Die Quelladresse
127.0.0.1 gilt für diesen lokalen Test. Die tatsächliche Client-IP am
Immich-Backend ist beim Zugriff über das VPN noch zu prüfen.
Zum Abschluss stoppte Hassan nur den Testproxy im Projekt
`/opt/immich-test` mit `sudo docker compose stop caddy`.

### Inbetriebnahme auf netsysman6 am 28.12.2026 – Hassan

Vor der Umstellung war Port 80 frei. Compose und Caddyfile bestanden
die Validierung. Die aktive Compose-Datei entsprach anschließend der
Fassung aus Commit `9403ce8`. Das Sicherungsverzeichnis der vorherigen
Konfiguration liegt unter `/var/backups/immich-phase03.4XSfrDI2`.

| Prüfung auf der VM | Ergebnis |
| --- | --- |
| Caddy | Container läuft, HTTP auf `10.33.18.206:80`, keine Host-Freigabe für 443 oder 2019 |
| Immich | Nach der Neuerstellung `healthy`, Port 2283 nur auf `127.0.0.1` |
| PostgreSQL und Valkey | Beide seit sechs Tagen aktiv und `healthy`, keine veröffentlichten Ports |
| Docker-Netze | `immich_proxy` und `immich_default` vorhanden |

Vom Mac mit aktivem Hochschul-VPN und dem oben beschriebenen Resolver
habe ich die Domain ohne SSH-Tunnel und ohne `--resolve` aufgerufen.

```bash
curl -sS -w '\nHTTP %{http_code}\n' http://groupf.informatik.hs-fulda.de/api/server/ping
```

Die Antwort war `{"res":"pong"}` mit HTTP 200. Der Aufruf belegt den
Zugriff vom VPN-Client. Ob andere Netze ausgeschlossen sind, lässt sich
aus diesem Test allein nicht ableiten.

### Betrieb und Fehlerdiagnose

Der Pfad führt vom VPN-Client über die interne VM-Adresse auf Port 80
zu Caddy und weiter zu `immich-server:2283`. Nur Immich verbindet
die beiden Compose-Netze. PostgreSQL und Valkey bleiben im Standardnetz
ohne Host-Ports. Die lokale Bindung von 2283 bleibt für SSH bestehen.

Vor der Umstellung die zugelassenen Netzpfade prüfen. Die Bindung an
die VM-Adresse allein schränkt die Quellnetze nicht ein. Die aktive
Compose-Datei sichern, die SSH-Sitzung offen halten und ein kurzes
Wartungsfenster abstimmen. Die neue Netzzuordnung kann Immich neu erstellen.
Die produktive `.env` und die Datenträger bleiben unverändert.

Nach Freigabe `config/compose.yaml` und `config/caddy/Caddyfile` mit
gleicher Unterstruktur unter `/opt/immich` bereitstellen. Dort vor dem
Start `sudo docker compose config --quiet` und
`sudo docker compose run --rm --no-deps caddy caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile`
prüfen. Bei geänderter Netzzuordnung zuerst
`sudo docker compose up -d --no-deps --wait immich-server` ausführen.
Sobald Immich bereit ist, `sudo docker compose up -d --no-deps caddy` starten.
Status über `sudo docker compose ps`, Protokolle über
`sudo docker compose logs --tail=30 caddy` prüfen. Nur den Proxy mit
`sudo docker compose stop caddy` anhalten.

Bei Problemen zuerst DNS und TCP-Port 80 prüfen. Für einen Vergleich
ohne Client-DNS vom VPN-Client aus
`curl --resolve groupf.informatik.hs-fulda.de:80:10.33.18.206 http://groupf.informatik.hs-fulda.de/api/server/ping`
aufrufen. Bei 404 den Hostnamen prüfen, bei 502 den Dienstnamen, das
gemeinsame Netz und die lokale API auf 2283 prüfen. Für den Rückfall
Caddy stoppen. Wenn das Logging aus Phase 05 aktiv ist, auch
`compose.override.yaml` sichern und aus dem Compose-Verzeichnis nehmen.
Die gesicherte Compose-Datei vor der Wiederherstellung prüfen, zurückspielen,
mit `sudo docker compose config --quiet` validieren und
`sudo docker compose up -d --no-deps immich-server` ausführen.
Danach den lokalen API-Ping und die Erreichbarkeit per SSH prüfen.

Der API-Aufruf über VPN auf Port 80 lieferte am 28.12.2026 HTTP 200.
Offen bleiben die Prüfung der
weitergeleiteten Header am Backend, der Zugriff mit Testkonto samt
Bildanzeige, Upload und Download sowie Neustart und Ressourcenmessung
in der Zielkonfiguration. Ergebnisse mit Datum und Review ergänzen.
