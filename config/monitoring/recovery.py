"""Isolierter Ausfalltest. Auf netsysman6 ohne sudo ausführen."""
import json, signal, threading, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from queue import Queue, Empty

PROM = 'http://127.0.0.1:19090/api/v1/'
LOKI = 'http://127.0.0.1:13100/loki/api/v1/'
client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
events = Queue()
fault = threading.Event()

class Probe(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_GET(self):
        if self.path != '/api/server/ping':
            self.send_error(404)
            return
        status = 503 if fault.is_set() else 200
        body = b'{"res":"pong"}' if status == 200 else b'{"res":"maintenance"}'
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        events.put([str(time.time_ns()),json.dumps({'status':status,'test':'recovery'})])

def read(url, **params):
    with client.open(url+'?'+urllib.parse.urlencode(params),timeout=5) as r:
        return json.load(r)['data']['result']

def send():
    batch=[]
    while True:
        try: batch.append(events.get_nowait())
        except Empty: break
    if batch:
        obj={'streams':[{'stream':{'job':'phase05-recovery','environment':'test'},'values':batch}]}
        req=urllib.request.Request(LOKI+'push',json.dumps(obj).encode(),{'Content-Type':'application/json'})
        with client.open(req,timeout=5) as r:
            if r.status != 204: raise RuntimeError('Loki push failed')

def log(s):
    print(time.strftime('%Y-%m-%d %H:%M:%S UTC ',time.gmtime())+s,flush=True)

def wait_for(target,code,alarm,limit):
    end=time.monotonic()+limit
    selector='{job="immich",path="recovery-test",instance="'+target+'"}'
    while time.monotonic()<end:
        send()
        vals={x['metric']['__name__']:float(x['value'][1]) for x in read(PROM+'query',query=selector[:-1]+',__name__=~"probe_http_status_code|probe_success|up"}')}
        alarms=read(PROM+'query',query='ALERTS'+selector[:-1]+',alertname="ImmichProbeFailed"}')
        state={a['metric']['alertstate'] for a in alarms}
        if (vals.get('up')==1 and vals.get('probe_http_status_code')==code
            and vals.get('probe_success')==int(code==200) and state==alarm):
            log(f"HTTP {code} | probe_success={int(code==200)} | alarm={','.join(state) or 'inactive'}")
            return
        time.sleep(3)
    raise RuntimeError(f'Timeout: {vals}, alert={state}')

def run():
    start=time.time_ns()
    path=Path(__file__).resolve().parent/'targets'/'recovery-test.yml'
    if path.exists(): raise SystemExit('Testziel existiert bereits. Kein Überschreiben.')
    with HTTPServer(('127.0.0.1',0),Probe) as server:
        target=f'http://127.0.0.1:{server.server_port}/api/server/ping'
        content=json.dumps([{'targets':[target],'labels':{'path':'recovery-test'}}])
        threading.Thread(target=server.serve_forever,daemon=True).start()
        with path.open('x') as out: out.write(content)
        try:
            path.chmod(0o644)
            log('Testziel '+target)
            wait_for(target,200,set(),75)
            fault.set()
            log('Testdienst liefert jetzt HTTP 503')
            wait_for(target,503,{'firing'},135)
            fault.clear()
            wait_for(target,200,set(),75)
            send()
            data=read(LOKI+'query_range',query='{job="phase05-recovery",environment="test"}',start=str(start),end=str(time.time_ns()),direction='forward',limit=100)
            codes=[json.loads(line)['status'] for stream in data for ts,line in stream['values']]
            if not codes or codes[0]!=200 or 503 not in codes or codes[-1]!=200:
                raise RuntimeError('Loki: incomplete sequence '+str(codes))
            log('Loki OK: '+str(codes))
        finally:
            fault.clear()
            if path.exists() and path.read_text()==content: path.unlink()
            server.shutdown()
            log('Test beendet. Immich unverändert.')
if __name__=='__main__':
    def stop(*args): raise KeyboardInterrupt
    for sig in (signal.SIGTERM,signal.SIGHUP): signal.signal(sig,stop)
    run()
