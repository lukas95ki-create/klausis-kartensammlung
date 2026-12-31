import json,io,contextlib,time,urllib.request as u,urllib.parse as p
from concurrent.futures import ThreadPoolExecutor as TP
with contextlib.redirect_stdout(io.StringIO()):
    from j1 import full; from n1 import B
J,M=json.load(open('j1.json')); ref={(s[1],s[2]) for s in J}; T=set()
for (j,e),(i,l,s) in B.items():
    if (j,e) in ref: T|={c[3] for a,b in full(s['link']+' (TCG)') for c in b if [x[1] for x in b]==[x[1] for x in l]}
T=sorted(t for t in T if t and t not in M); print(len(T))
def go(b):
    for _ in range(3):
        try: d=json.load(u.urlopen(u.Request('https://bulbapedia.bulbagarden.net/w/api.php',data=p.urlencode(dict(action='query',titles='|'.join(b),redirects=1,format='json')).encode(),headers={'User-Agent':'set-check/1'}),timeout=30)); return {x['from']:x['to'] for x in d['query'].get('normalized',[])+d['query'].get('redirects',[])}
        except Exception as e: time.sleep(2)
    print('fehler'); return {}
with TP(4) as t:
    for r in t.map(go,[T[i:i+50] for i in range(0,len(T),50)]): M|=r
json.dump([J,M],open('j1.json','w'),ensure_ascii=False)
