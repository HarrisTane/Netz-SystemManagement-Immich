#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
curl -fsS --noproxy '*' --max-time 4 http://127.0.0.1:13100/ready
sudo docker compose config --quiet
if [[ -z "$(sudo docker compose ps -q collector)" && -n "$(ss -H -lun 'sport = :15140')" ]]; then
  echo "UDP 15140 belegt"; exit 1
fi
sudo docker compose up -d collector
for i in {1..15}; do
  if sudo docker compose logs --tail=10 collector | grep -q 'Ready: 127.0.0.1:15140'; then break; fi
  sleep 1
done
sudo docker compose logs --tail=10 collector | grep 'Ready: 127.0.0.1:15140'
since=$(date +%s%N)
sudo docker run --rm --pull=never --network none --log-driver=syslog \
  --log-opt syslog-address=udp://127.0.0.1:15140 --log-opt syslog-format=rfc5424 \
  --log-opt tag=immich-check \
  caddy@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 \
  sh -ec '
    printf "%s\n" ":8080 {" "  log {" "    output stdout" "    format json" "  }" "  respond OK 200" "}" > /tmp/Caddyfile
    caddy start --config /tmp/Caddyfile --adapter caddyfile 2>/tmp/start.log || { cat /tmp/start.log >&2; exit 1; }
    wget -qO- http://127.0.0.1:8080/check
    caddy stop
  ' >/dev/null
python3 - "$since" <<'PY'
import json,time,sys,urllib.request,urllib.parse
client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for _ in range(15):
    time.sleep(1)
    q=urllib.parse.urlencode(dict(query='{job="caddy",environment="pipeline-test"}',start=sys.argv[1],end=str(time.time_ns()),limit=5))
    with client.open('http://127.0.0.1:13100/loki/api/v1/query_range?'+q,timeout=4) as resp:
        for stream in json.load(resp)['data']['result']:
            for ts,line in stream['values']:
                e=json.loads(line)
                if set(e)=={'status','duration_ms'} and e['status']==200:
                    print('Caddy -> Collector -> Loki OK:',line)
                    sys.exit(0)
sys.exit('Testeintrag fehlt. Bitte nur die Collector-Meldungen prüfen.')
PY
