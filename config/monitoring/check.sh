#!/bin/sh
set -eu
cd "$(dirname "$0")"
sudo docker compose config --quiet
for port in 19090 19100 19115; do
  if [ -n "$(ss -H -ltn "sport = :$port")" ]; then
    echo "Port $port belegt. Kein Start."
    exit 1
  fi
done
sudo docker compose pull
sudo docker compose run --rm --no-deps --entrypoint /bin/promtool prometheus check config /etc/prometheus/prometheus.yml
sudo docker compose run --rm --no-deps blackbox --config.file=/etc/blackbox.yml --config.check
echo "Konfiguration geprüft. Keine dauerhaften Dienste gestartet."
