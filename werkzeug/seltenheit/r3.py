import json,re,os,collections as C
B,N=json.load(open('b.json')); P,W,A,K=json.load(open('r.json'))
c=C.Counter();low=set('CUR')
for l in('ja','ko'):
    for k,(e,s) in N[l].items():
        x,y=B[l].get(k),B['en'][e]
        if s>.85 and x in low and y in low: c[x==y]+=1
print('C/U/R gleich',c)
uselow=c[True]/sum(c.values())>.93
prem=set('RR RRR SR AR SAR UR HR S SSR K A ACE CHR CSR MUR BWR'.split())
os.makedirs('/home/user/klausis-kartensammlung/selten',exist_ok=True)
FIX=json.load(open('kofix.json')) # aus ko.py
JN={f"{s['id']}|{c[0]}":c[1] for s in K['ja'] for c in s['c']}
for l in K:
    out={};cnt=C.Counter();n=0
    for s in K[l]:
        for c in s['c']:
            k=str(c[7] if len(c)>7 and c[7] else c[0]); q=f"{s['id']}|{k}"; r=B[l][q]; n+=1
            if l=='ko' and q in FIX: r=B['ja'].get(s['id']+'|'+FIX[q]) # koreanische Trainer sind anders nummeriert
            if l not in('de','en'):
                e,t=N[l].get(q,(None,0)); y=B['en'].get(e) if t>.82 else None
                v=c[5] if len(c)>5 else ''
                if v=='Meisterball-Reverse': r='MB'
                elif v=='Pokéball-Reverse': r='PB'
                elif s['s']=='Promos & Boxen' or s['id'] in('SVP','SP','SMP','XYP','MP','SV-P'): r='PR'
                elif y in prem and (not r or (r=='SR' and y in('S','SSR'))): r=y
                elif not r and uselow and y in low: r=y
            if r=='MUR' and s['s']!='Mega-Entwicklung': r='UR' # gibt es erst seit der Mega-Reihe
            if r: out.setdefault(s['id'],{}).setdefault(r,[]).append(k); cnt[r]+=1
    f=f'/home/user/klausis-kartensammlung/selten/{l}.js'
    open(f,'w').write("window.SELTEN=window.SELTEN||{};SELTEN."+l+"="+json.dumps({s:{r:','.join(x) for r,x in d.items()} for s,d in out.items()},ensure_ascii=False,separators=(',',':'))+";\n")
    print(l,sum(cnt.values()),'von',n,os.path.getsize(f)//1024,'KB',cnt.most_common())
