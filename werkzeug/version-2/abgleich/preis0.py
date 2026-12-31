import json,re,collections as C
B='/tmp/claude-0/s/866578010529/scratchpad/'; rows,ids=json.load(open(B+'cm/map1.json')); K=json.load(open(B+'gap/kat.json'))
G={g['idProduct']:g for g in json.load(open(B+'cm/price_guide_6.json'))['priceGuides']}
nn=lambda x:re.sub(r'^([A-Za-z]*)0*(?=\d)',r'\1',str(x)).lower(); al={'S-P':'SP','SV-P':'SVP','M-P':'MP','SM-P':'SMP'}
P={}
for i,l in ids.items():
    for s,n,w in l:
        for lg in (('en','de') if w else ('ja',)): P.setdefault((lg,al.get(s,s) if not w else s,nn(n)),[]).append(int(i))
out={}
for lg in ('de','en','ja'):
    for s in K[lg]:
        r=[]
        for c in s['c']:
            q=[G[i] for i in P.get((lg,s['id'],nn(c[0])),[]) if i in G]; t=[(x.get('trend') or x.get('avg30') or x.get('trend-holo'),x) for x in q]; t=[x for x in t if x[0]]
            if t: v,x=min(t,key=lambda y:y[1]['idProduct']); h=x.get('trend-holo') or 0; r.append(f"{c[7] if len(c)>7 and c[7] else c[0]}:{round(v*100)}"+(f"/{round(h*100)}" if h>=1 and h>v*1.5 else ''))
        if r: out.setdefault(lg,{})[s['id']]=','.join(r)
json.dump({'stand':'2026-12-30','l':out},open(B+'cm/preise.json','w'),separators=(',',':')); print({l:sum(len(x.split(',')) for x in out[l].values()) for l in out})
