#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
sudo docker compose config --quiet
if ! sudo test -e /var/lib/immich-phase05-loki; then
  sudo install -d -m 700 -o 10001 -g 10001 /var/lib/immich-phase05-loki
fi
sudo docker compose run --rm --no-deps loki -config.file=/etc/loki/immich.yaml -verify-config=true
sudo docker compose up -d loki
for i in {1..45}; do
  if curl --noproxy '*' -fsS --max-time 2 http://127.0.0.1:13100/ready 2>/dev/null; then
    sudo docker logs --since 144h --tail 500 immich-caddy-test-caddy-1 2>&1 | python3 import.py
    exit 0
  fi
  sleep 2
done
sudo docker compose logs --tail 12 loki
exit 1
