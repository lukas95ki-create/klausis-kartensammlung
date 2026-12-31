import json,re,os,glob,collections as C
B='/tmp/claude-0/s/866578010529/scratchpad/'; D=B+'rar/t/cards-database-master/'
rows,ids=json.load(open(B+'cm/map1.json')); K=json.load(open(B+'gap/kat.json')); R={r[0]:r for r in rows}
S={}
for base in ('data','data-asia'):
    for sf in glob.glob(D+base+'/*/*.ts'):
        t=open(sf,encoding='utf8').read(); m=re.search(r'\bid:\s*["\']([^"\']+)',t); c=re.findall(r'cardmarket:\s*(\d+)',t)
        if m:
            for x in c: S.setdefault(int(x),[]).append((base,m[1]))
print('set-ids',len(S),'in Liste',sum(e in R for e in S),'Karten',sum(R[e][1] for e in S if e in R))
L=[r for r in rows if r[0] not in S]; print('ohne Set-Id',len(L),sum(r[1] for r in L))
have={l:{s['id']:s for s in K[l]} for l in K}
nosets=[(r,S[r[0]]) for r in rows if r[0] in S and not any(i.lower() in {k.lower() for l in have for k in have[l]} or i in('S-P','SM-P','SV-P','M-P') for _,i in S[r[0]])]
print('Set-Id bekannt, aber nicht im Katalog:',len(nosets),sum(r[1] for r,_ in nosets)); [print('  ',r[:3],r[4],s) for r,s in nosets[:60]]
json.dump({str(k):v for k,v in S.items()},open('setids.json','w'))
