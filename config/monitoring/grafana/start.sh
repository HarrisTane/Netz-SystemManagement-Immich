#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 - <<'PY'
import json,urllib.request
url='http://127.0.0.1:19090/api/v1/targets?state=active'
targets=json.load(urllib.request.urlopen(url,timeout=5))['data']['activeTargets']
node=next((x for x in targets if x['labels'].get('job')=='node'),None)
if node is None or node['health']!='up':
    raise SystemExit('Node Exporter: '+(str(node['health'])+' '+node['lastError'] if node else 'Ziel fehlt'))
print('Node Exporter: OK')
PY
if [ -n "$(ss -H -ltn 'sport = :13000')" ]; then echo "Port 13000 belegt"; exit 1; fi
sudo docker compose config --quiet
sudo docker compose pull grafana
sudo -v
secret=/etc/immich-phase05/admin_password
if ! sudo test -e "$secret"; then
  sudo install -d -m 700 /etc/immich-phase05
  python3 - <<'PY'
import getpass,subprocess
pw=getpass.getpass('Grafana admin password (min. 16 characters): ')
if len(pw)<16 or pw!=pw.strip() or pw!=getpass.getpass('Repeat password: '):
    raise SystemExit('Invalid or different passwords')
subprocess.run(['sudo','-n','install','-m','0400','-o','472','/dev/stdin','/etc/immich-phase05/admin_password'],input=pw.encode(),check=True)
PY
fi
sudo docker compose up -d grafana
for i in $(seq 1 45); do
  if curl -fsS --max-time 2 http://127.0.0.1:13000/api/health 2>/dev/null; then echo; exit 0; fi
  sleep 2
done
echo "Grafana not ready. Check sudo docker compose logs --tail=15 grafana"
exit 1
