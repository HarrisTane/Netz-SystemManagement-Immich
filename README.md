# Netz- & Systemmanagement – Immich (WiSe 2026/27)

**Status:** Phase 1 – Repo, Machbarkeit und Architektur. Noch keine Installation.

**Ziel:** Immich auf der bereitgestellten Hochschul-VM mit Domain/HTTPS und Reverse Proxy, Authentication Provider, Fail2Ban, Monitoring, Observability, externer PostgreSQL-Datenbank sowie automatisiertem, externem Backup und dokumentiertem Restore betreiben.

## Voraussetzungen / Risikopunkte
- VM `netsysman6`: Ubuntu 26.04.1 LTS, x86_64, 4 vCPU, **3,3 GiB RAM**, 3,8 GiB Swap, 100-GiB-Disk (Root-LV ~49 GiB), 38 GiB frei. RAM liegt unter offiziellem Immich-Minimum (6 GB); eine Erweiterung oder belastbare Low-Memory-Entscheidung ist vor Deployment erforderlich.
- `harris` ist in `sudo`, `sudo -n` konnte ohne Passwort nicht ausführen; Docker/Compose bisher nicht installiert.
- Offene Entscheidungen: Hochschul-DNS, Ports 80/443, SSH-Key-Zugang, sudo-Test, LVM-Freiraum, externes Backup-Ziel, Teammitglieder und Zustimmung des Dozenten zur Dienstwahl.

## Sieben Phasen
| Phase | Hauptverantwortung | Review | Fertig, wenn ... |
|---|---|---|---|
| 1. Repo & Machbarkeit | A | B | GitHub main geschützt; beide Kollaboratoren; VM-Ressourcen, Rechte, DNS/Ports, Backup-Ziel und Architektur dokumentiert |
| 2. Host & Immich | B | A | Docker Compose, Immich (ohne ML), separate PostgreSQL-Instanz mit kompatibler Vector-Erweiterung, Valkey; Upload/Neustart/Download nachgewiesen |
| 3. Domain & HTTPS | A | B | Domain, Caddy, gültige TLS-Kette, externe HTTPS-Probe; nur notwendige Ports exponiert |
| 4. Auth & Hardening | B | A | Externer OIDC-Provider in Immich, mobile Anmeldung, sichere SSH-/Firewall-Regeln und kontrollierter Fail2Ban-Ban-Test |
| 5. Monitoring & Observability | A | B | Externer HTTPS-Check, Host-/Service-Metriken, zentral abrufbare Logs und nachvollziehbare Störungsdiagnose |
| 6. Backup & Restore | B | A | automatische DB-/Datei-/Config-Sicherung auf getrenntes Ziel, Aufbewahrung, Backup-Fehlererkennung, dokumentierter Test-Restore |
| 7. Abnahme & Abgabe | A+B (getrennte Arbeitspakete) | gegenseitig | Abnahmeprotokoll, PDF 5–10 Seiten, `config/`, KI-Nutzung separat, ZIP, gleiche Präsentationsanteile, Fragerunde |

**Prozess:** Issue → `feat/pXX-kurzthema` → PR → Review durch andere Person → erfolgreiche Checks → Squash-Merge nach `main`. Keine direkten Pushes zu `main`.

**Wichtig:** Vor Inbetriebnahme die *release-kompatiblen* Konfigurationen aus der offiziellen Immich-Dokumentation übernehmen und pinnen; nicht blind `latest` nutzen. Zugangsdaten/echte Fotos nie committen.

## Dokumentation
- `docs/requirements.md`: Professor-Kriterien und Nachweisplan.
- `docs/operations.md`: im Projektverlauf zu ergänzende Inbetriebnahme, Wartung, Backup/Restore und Tests; daraus finale PDF generieren.
- `ai-usage.md`: KI-Werkzeuge/Modelle, Harness und Einsatzzwecke transparent dokumentieren.

## Nützliche Befehle (nach Installation)
- `docker compose -f config/compose.yaml config` – Konfiguration validieren.
- `docker compose -f config/compose.yaml ps` – Dienststatus prüfen.
- `docker stats --no-stream` – Speicherverbrauch kontrollieren.

## Aktueller Stand
Dieses Starter-Paket ist **nur ein Projektgerüst**. Die Hosting-Konfiguration wird in Phase 2 über einen Pull Request erstellt, sobald die technische Freigabe vorliegt.
