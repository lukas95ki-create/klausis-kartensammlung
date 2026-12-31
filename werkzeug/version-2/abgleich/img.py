import json,re,urllib.request as u,collections as C
from concurrent.futures import ThreadPoolExecutor as TP
M=json.load(open('/tmp/claude-0/s/866578010529/scratchpad/gap/miss.json'))['ja']
def get(url,head=0):
    for _ in range(3):
        try:
            r=u.urlopen(u.Request(url,method='HEAD' if head else 'GET',headers={'User-Agent':'set-check/1'}),timeout=20); return True if head else json.load(r)
        except u.HTTPError as e:
            if e.code in(403,404): return None
        except Exception: pass
    return None
S=dict(zip(M,TP(6).map(lambda s:get('https://api.tcgdex.net/v2/ja/sets/'+s),M)))
ti={}
for s,d in S.items():
    for c in (d or {}).get('cards',[]): ti[s,c['localId']]=c.get('image')
jobs=[(s,n) for s in M for n,_,_ in M[s]]
def lim(x):
    s,n=x; a={'S-P':'SP','SV-P':'SVP','M-P':'MP','SM-P':'SMP'}.get(s,s); k=re.sub(r'^0+(?=\d)','',n); p=f'l{a}/{a}_{k}_R_JP'
    return p if get('https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpc/'+p[1:]+'_SM.png',1) else None
LI=dict(zip(jobs,TP(24).map(lim,jobs)))
def tc(x):
    i=ti.get(x); return 't'+i.split('tcgdex.net/')[1] if i and get(i+'/low.webp',1) else None
TI=dict(zip(jobs,TP(24).map(tc,jobs)))
o=C.Counter(); r={}
for j in jobs: r['|'.join(j)]=LI[j] or TI[j]; o['limitless' if LI[j] else 'tcgdex' if TI[j] else 'ohne']+=1
print(o); print('ohne bild:',C.Counter(j[0] for j in jobs if not r['|'.join(j)]).most_common(60))
json.dump(r,open('img.json','w'))
