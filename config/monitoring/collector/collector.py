"""Nur HTTP-Status, Zeit und Dauer aus lokalen Caddy-Zugriffen übernehmen."""
import json, socket, time, urllib.request
from decimal import Decimal
from queue import Queue, Full, Empty
from threading import Thread

URL='http://127.0.0.1:13100/loki/api/v1/push'
client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
streams={'immich-caddy':'live','immich-check':'pipeline-test'}
queue=Queue(maxsize=4096)

def parse(packet):
    prefix,sep,body=packet.partition(b'{')
    fields=prefix.split()
    if not sep or len(fields)<4: return
    env=streams.get(fields[3].decode('ascii'))
    if not env: return
    e=json.loads(sep+body,parse_float=Decimal)
    if not isinstance(e,dict) or not str(e.get('logger','')).startswith('http.log.access'): return
    code=e['status']
    if type(code)!=int or not 100<=code<=599: return
    if not isinstance(e['ts'],(int,Decimal)) or not isinstance(e['duration'],(int,Decimal)): return
    if not 0<=e['duration']<=86400 or abs(float(e['ts'])-time.time())>300: return
    line=json.dumps({'status':code,'duration_ms':round(float(e['duration'])*1000,3)},allow_nan=False)
    return env,[str(int(e['ts']*1000000000)),line]

def deliver():
    while True:
        batch=[queue.get()]
        time.sleep(0.25)
        while len(batch)<250:
            try: batch.append(queue.get_nowait())
            except Empty: break
        groups={}
        for env,item in batch: groups.setdefault(env,[]).append(item)
        payload={'streams':[{'stream':{'job':'caddy','environment':env},'values':sorted(rows)} for env,rows in groups.items()]}
        req=urllib.request.Request(URL,json.dumps(payload).encode(),{'Content-Type':'application/json'})
        for delay in (0,1,2,4,8):
            time.sleep(delay)
            try:
                with client.open(req,timeout=4) as response:
                    if response.status==204: break
            except OSError: pass
        else: print('Loki nicht erreichbar, verworfene Einträge:',len(batch))

if __name__=='__main__':
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind(('127.0.0.1',15140))
        Thread(target=deliver,daemon=True).start()
        print('Ready: 127.0.0.1:15140')
        while True:
            raw,_=sock.recvfrom(65535)
            try:
                item=parse(raw)
                if item: queue.put_nowait(item)
            except Full: print('Warteschlange voll')
            except (ValueError,KeyError,TypeError,ArithmeticError,RecursionError): pass
