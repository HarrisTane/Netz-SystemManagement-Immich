"""Einmaliger Import ausgewählter Caddy-Felder, ohne Rohdaten zu speichern."""
import json,sys,math,urllib.request,urllib.parse
from decimal import Decimal
from pathlib import Path
client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
base='http://127.0.0.1:13100/loki/api/v1/'
def parse(lines):
    out=[]
    for line in lines:
        try:
            e=json.loads(line,parse_float=Decimal)
            if not e.get('logger','').startswith('http.log.access'): continue
            status=int(e['status'])
            ms=round(float(e['duration'])*1000,3)
            ts=int(e['ts']*1000000000)
            if not 100<=status<=599 or not math.isfinite(ms) or ms<0 or ts<=0: continue
            out.append([str(ts),json.dumps(dict(status=status,duration_ms=ms))])
        except (ValueError,TypeError,KeyError,AttributeError,OverflowError): continue
    return sorted(out,key=lambda item:int(item[0]))
if __name__=='__main__':
    rows=parse(sys.stdin)
    if not rows: sys.exit('Keine Caddy-Zugriffslogs gefunden. Loki läuft ohne Import.')
    labels={'job':'caddy','environment':'phase03-test'}
    data=json.dumps({'streams':[dict(stream=labels,values=rows)]}).encode()
    with client.open(urllib.request.Request(base+'push',data,{'Content-Type':'application/json'}),timeout=10) as r:
        if r.status!=204: sys.exit('Import fehlgeschlagen')
    print('Loki accepted:',len(rows))
    query=urllib.parse.urlencode(dict(query='{job="caddy",environment="phase03-test"}',start=rows[0][0],end=str(int(rows[-1][0])+1_000_000_000),limit=1))
    with client.open(base+'query_range?'+query,timeout=10) as r:
        result=json.load(r)['data']['result']
    if not result: sys.exit('Abfrage noch ohne Ergebnis')
    print('Loki query OK:',result[0]['values'][0][1])
