import json,urllib.request as u,urllib.parse as p,os,collections as C
from concurrent.futures import ThreadPoolExecutor as TP
P,W,A,K=json.load(open('r.json')); L={'de':'de','en':'en','ja':'ja','ko':'ko','tw':'zh-tw','zh':'zh-cn'}
def g(x):
    l,i=x; f=f'api/{l}_{i.replace("/","_")}.json'
    if os.path.exists(f): return json.load(open(f))
    for _ in range(3):
        try: d=json.load(u.urlopen(u.Request(f'https://api.tcgdex.net/v2/{L[l]}/sets/{p.quote(i)}',headers={'User-Agent':'set-check/1'}),timeout=30)); json.dump(d,open(f,'w')); return d
        except Exception as e: pass
for l in L:
    sets=json.load(open(f'../sets-{L[l]}.json')); have={s['id'].lower() for s in K[l]}
    miss=[s for s in sets if s['id'].lower() not in have]
    with TP(16) as t: D=[d for d in t.map(g,[(l,s['id']) for s in miss]) if d]
    D=[d for d in D if d.get('serie',{}).get('id')!='tcgp']
    print('##',l,'im Katalog',len(have),'fehlen',len(D),'Karten',sum(len(d['cards']) for d in D),'mit Bild',sum('image' in c for d in D for c in d['cards']))
    print(' | '.join(f"{d['id']} {d['name'][:22]} {d.get('releaseDate','')[:4]} {len(d['cards'])}/{d['cardCount']['total']} b{sum('image' in c for c in d['cards'])}" for d in sorted(D,key=lambda d:d.get('releaseDate',''))))
# vorhandene Sets mit fehlenden Karten
for l in('de','en'):
    for s in K[l]:
        d=g((l,s['id']))
        if d and len(d['cards'])>len(s['c']): print('unvollständig',l,s['id'],len(s['c']),len(d['cards']))
