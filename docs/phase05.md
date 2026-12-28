# Phase 05 – Monitoring und Observability

Entwurf vom 28.12.2026 · Umsetzung Hassan · Review Harris ausstehend

## Messpunkte auf netsysman6

Der Testaufbau läuft als separates Compose-Projekt unter Linux im Host-Netz.
Alle drei Dienste lauschen auf 127.0.0.1. Lokale Benutzer der VM können die
Endpunkte erreichen. Es gibt keine Freigabe über Caddy. Der Blackbox Exporter
kann Ziele im Netz der VM ansprechen und darf nicht öffentlich erreichbar sein.

| Dienst | Port | Aufgabe |
| --- | --- | --- |
| Prometheus | 19090 | Messungen alle 15 Sekunden, lokale Regeln, Aufbewahrung 7 Tage oder 1 GiB Blockdaten |
| Node Exporter | 19100 | CPU, Arbeitsspeicher und Systemlast der Linux-VM |
| Blackbox Exporter | 19115 | HTTP 200 und JSON-Feld res mit Wert pong, keine Weiterleitungen |

Das Backend wird direkt über 127.0.0.1:2283 geprüft. Für den freigegebenen
internen HTTP-Zugang die Datei targets/domain.yml.disabled als
targets/domain.yml kopieren. Prometheus liest die neue Datei automatisch ein.
Vorher den Prüfpfad mit Phase 04 abstimmen. Eine Weiterleitung zur Anmeldung
gilt im Test als Fehler. Die Überwachung auf derselben VM erkennt keinen
Ausfall der gesamten VM. Dafür ist ein zweiter autorisierter Messpunkt im
NetLab erforderlich. Regeln erzeugen lokale Alarme, noch keine Nachrichten.

## Betrieb des Testaufbaus

Im Verzeichnis config/monitoring auf der VM mit `sh check.sh` freie Ports,
Images und Konfiguration prüfen. Nach erfolgreicher Prüfung separat mit
`sudo docker compose up -d` starten. Einmal nach zwei Messintervallen die
Targets unter /targets prüfen. Für die Oberfläche vom Client aus den
SSH-Tunnel `ssh -N -L 127.0.0.1:19090:127.0.0.1:19090 newspring@10.33.18.206`
öffnen. Prometheus ist dann unter http://127.0.0.1:19090 erreichbar.
Zum Anhalten im Monitoring-Verzeichnis `sudo docker compose stop` verwenden.
Mit `restart: unless-stopped` starten die sechs Dienste mit Docker erneut,
sofern sie zuvor liefen. Manuell gestoppte Container bleiben gestoppt.

| Frage | PromQL |
| --- | --- |
| Liefert der Exporter Messwerte? | `up{job="immich"}` |
| Antwortet Immich wie erwartet? | `probe_success{job="immich"}` |
| Welchen HTTP-Status sehen wir? | `probe_http_status_code` |
| Wie lange dauert die Prüfung? | `probe_duration_seconds` |
| CPU-Auslastung in Prozent | `100 * (1 - avg(rate(node_cpu_seconds_total{mode="idle"}[5m])))` |
| Verfügbarer RAM in GiB | `node_memory_MemAvailable_bytes / 1024^3` |

### Grafana, Loki und Collector

Nach dem ersten erfolgreichen Abruf der Node-Metriken im Verzeichnis
`config/monitoring` mit `sh grafana/start.sh` Grafana einrichten.
Das Startpasswort liegt auf der VM unter `/etc/immich-phase05/admin_password`.
Für den Zugriff vom Client den Tunnel mit
`ssh -N -L 127.0.0.1:13000:127.0.0.1:13000 newspring@10.33.18.206`
öffnen und im Browser `http://127.0.0.1:13000` aufrufen.

`bash loki/start.sh` startet Loki und versucht anschließend, die Logs des
Testcontainers `immich-caddy-test-caddy-1` zu importieren. Fehlen diese Logs,
kann der Import trotz laufendem Loki fehlschlagen. Sobald Loki bereit ist,
prüft `bash collector/start.sh` die Übertragung mit einem eigenen Testzugriff.

## Diagnose und noch offene Abnahme

Bei up=0 zuerst den Messdienst prüfen. Bei up=1 und probe_success=0
HTTP-Status und Laufzeit vergleichen. Ist nur der Domainpfad betroffen,
DNS, Weiterleitung und Caddy prüfen. Auf der VM
zeigt folgender Aufruf im Monitoring-Verzeichnis nur UTC-Zeit, Status und Dauer:

```bash
sudo docker compose --project-directory /opt/immich logs --no-log-prefix --since 15m caddy | python3 access.py
```

## Prüfprotokoll vom 28.12.2026 – Hassan

Grafana 13.4.1 (Port 13000) zeigte für die Immich-API HTTP 200, den Node
Exporter als erreichbar sowie CPU- und RAM-Werte. Loki 3.7.11 (Port 13100)
übernahm einmalig 169 gefilterte Caddy-Zugriffe. Im Dashboard waren zwei
4xx-Antworten und keine 5xx-Antworten zu sehen.

Kurz nach dem Start zeigte `sudo docker stats --no-stream` für Prometheus
29,14 MiB RAM, für den Blackbox Exporter 5,098 MiB und für den Node Exporter
3,16 MiB. Grafana und Loki liefen zu diesem Zeitpunkt noch nicht.

### Kontrollierter Ausfall und Wiederherstellung

Hassan startete mit `python3 recovery.py` einen separaten HTTP-Dienst auf
`127.0.0.1:46297`. Das Skript änderte die Antwort des Testdienstes gezielt
auf 503 und nach Auslösung des Alarms wieder auf 200. Immich lief unverändert.

| Uhrzeit (UTC) | Beobachtung |
| --- | --- |
| 10:57:38 | HTTP 200, probe_success=1, Alarm inaktiv. Unmittelbar danach Beginn der Störung. |
| 10:58:59 | HTTP 503, probe_success=0, ImmichProbeFailed im Zustand firing. |
| 10:59:14 | HTTP 200, probe_success=1, Alarm wieder inaktiv. |
| 10:59:15 | Test beendet und temporäres Prüfziel entfernt. |

Der Test erkannte den aktiven Alarm 81 Sekunden nach Beginn der Störung.
15 Sekunden später bestätigte er die Erholung. Die Messintervalle und die
Haltezeit der Regel (eine Minute) beeinflussen diese Beobachtungszeiten.

Die Loki-Abfrage `{job="phase05-recovery",environment="test"}` ergab im
Testzeitraum die Folge `200, 503, 503, 503, 503, 503, 200`. Der Exporter
blieb erreichbar. Die Ursache war die gezielt geänderte HTTP-Antwort.
Die Testprotokolle gehören zu einem eigenen Datenstrom, getrennt vom
Caddy-Import.

## Laufende Logübernahme

`bash start.sh` in `config/monitoring/collector` startet den Collector und
prüft den Weg bis Loki mit einem temporären Caddy ohne externes Netzwerk.
Am 28.12.2026 empfing der Collector auf `127.0.0.1:15140/udp` den Testzugriff.
Die Abfrage in Loki ergab für `{job="caddy",environment="pipeline-test"}`
den Eintrag `{"status": 200, "duration_ms": 0.082}`. Die Dauer bezieht sich
auf die HTTP-Anfrage beim Test-Caddy. Der produktive Proxy war nicht beteiligt.

Der Collector läuft bis zum Stopp mit `sudo docker compose stop collector`.

Für den laufenden Betrieb `collector/caddy.logging.yaml` als
`/opt/immich/compose.override.yaml` ablegen. In `/opt/immich`
`sudo docker compose up -d --no-deps caddy` ausführen. Docker sendet
Caddy-Logs per UDP an 127.0.0.1:15140. Der Collector übergibt nur Zeit,
HTTP-Status und Dauer an Loki. Bei Ausfällen können Einträge verloren gehen.
Für die Live-Ansicht `caddy-live.json` aus dem Collector-Verzeichnis nach
`../grafana/dashboards/` kopieren. Der Stream `environment="live"` ist
vom Test und vom einmaligen Import getrennt.

### Domain und Live-Logs am 28.12.2026 – Hassan

Der Mac erreichte über das Hochschul-VPN den Ping-Endpunkt unter
`http://groupf.informatik.hs-fulda.de/api/server/ping` mit HTTP 200 und
`{"res":"pong"}`. Nach Aktivierung von `targets/domain.yml` meldete
Prometheus für `backend` und `domain` jeweils `probe_success=1`.

Die Loki-Abfrage `{job="caddy",environment="live"}` lieferte drei
HTTP-200-Antworten im Abstand von jeweils rund 15 Sekunden.
Die Dauer betrug in zeitlicher Reihenfolge 4,546 ms, 4,641 ms und 7,072 ms.

### Neustartverhalten am 28.12.2026 – Hassan

Nach der Sicherung der vier Compose-Dateien habe ich die Neustartregel
auf `unless-stopped` gesetzt. `docker inspect` bestätigte die Regel und
den Zustand `running` für Prometheus, Node Exporter, Blackbox Exporter,
Grafana, Loki und den Collector. Die VM wurde dabei nicht neu gestartet.

## Offen

- Automatischen Start beim nächsten geplanten VM-Neustart prüfen.
- Die laufende Überwachung befindet sich auf derselben VM wie Immich.
  Ein dauerhafter externer Messpunkt fehlt.
- Entscheidung über externe Benachrichtigungen und Review durch Harris.
