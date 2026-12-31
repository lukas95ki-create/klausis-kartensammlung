import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from zu4 import *
# DP1b: gleiche Karten wie DP1a
a={(c[1],i):None for i,c in enumerate([])}; s1=next(s for s in KA['ja'] if s['id']=='DP1a'); s2=next(s for s in KA['ja'] if s['id']=='DP1b'); q=C.defaultdict(list)
for c in s1['c']:
    v=fertig[('ja','DP1a')].get(fest(c)); 
    if v: q[c[1]].append(v)
for c in s2['c']:
    if fest(c) not in fertig[('ja','DP1b')] and q.get(c[1]): fertig[('ja','DP1b')][fest(c)]=q[c[1]].pop(0) if len(q[c[1]])>1 else q[c[1]][0]
# Chinesisch: gleiche Anzahl; wo Namen da sind, müssen sie passen
code={}
for e in byE:
    m=re.match(r'(C[SB][A-Z]*[\d.]*[a-zA-Z]*?C): ',N.get(e) or ''); 
    if m and e not in tab.A: code[m[1]]=e
for e,x in tab.M.items():
    for t in x:
        if t[0]=='zh': code[t[1]]=e
code['30thC']='6603'
zn=C.Counter()
for s in KA['zh']:
    e=code.get(s['id']); 
    if not e: continue
    F=fertig[('zh',s['id'])]; hat=[c for c in s['c'] if c[1]]; q=byE[e]; cs=[c for c in s['c']]
    if len(cs)==len(q):
        ok=sum(1 for c,p in zip(cs,q) if c[1] and gleich(eng('zh',c),p)); 
        if hat and ok<len(hat)*.85: 
            print('zh Reihenfolge passt nicht',s['id'],ok,len(hat)); a=C.defaultdict(list); b=C.defaultdict(list)
            for p in q: a[pn(p)].append(p)
            for c in cs: b[g(eng('zh',c))].append(c)
            for k,v in b.items():
                if k and len(a.get(k,[]))==len(v):
                    for c,p in zip(v,a[k]): F[fest(c)]=p['idProduct']
        else:
            for c,p in zip(cs,q): F[fest(c)]=p['idProduct']
    elif len(hat)>len(cs)*.9:
        a=C.defaultdict(list); b=C.defaultdict(list); u=C.OrderedDict()
        for c in cs: u.setdefault(str(c[0]),[]).append(c)
        for p in q: a[pn(p)].append(p)
        for c in u.values(): b[g(eng('zh',c[0]))].append(c)
        for k,v in b.items():
            if len(a.get(k,[]))==len(v):
                for c,p in zip(v,a[k]):
                    x=[y for y in c if len(y)<6 or not y[5]] or (c if len(c)==1 else [])
                    if x: F[fest(x[0])]=p['idProduct']
    print(s['id'],'Katalog',len(cs),'CM',len(q),'Namen',len(hat),'zugeordnet',len(F))
alle=set()
for x in fertig.values(): alle|=set(x.values())
for v in belegt.values(): alle|=v
zc=set(code.values()); of=[]
for e,ps in byE.items():
    if e in tab.A or e in tab.WEG or e in zc: continue
    fr=[p for p in ps if p['idProduct'] not in alle]
    if len(fr)>len(ps)*.5: print('OFFEN',e,len(ps),len(fr),L[e]['t'],(N.get(e) or '')[:40],[p['name'][:22] for p in ps[:3]])
json.dump({l:{s:F for (a,s),F in fertig.items() if a==l and F} for l in ('en','de','ja','zh')},open('zuordnung.json','w'),separators=(',',':'))
json.dump({k:v for k,v in neu.items() if v},open('neu_nr.json','w'),ensure_ascii=False)
json.dump(heim,open('heim.json','w'))
print({l:(sum(len(v) for (a,_),v in fertig.items() if a==l),sum(len(s['c']) for s in KA[l])) for l in ('en','de','ja','zh')})
# Was bei Cardmarket noch übrig ist, je bekannter Ausgabe
rest=[]; mc=C.defaultdict(list)
for (l,s),F in fertig.items():
    if l in('en','ja'):
        st=next(x for x in KA[l] if x['id']==s)
        for c in st['c']:
            v=F.get(fest(c)); 
            if v: mc[(l,str(P[v]['idExpansion']),P[v]['idMetacard'])].append((s,str(c[0]),c))
heim2={}
for (l,s),v in paar.items():
    if l in('en','ja'):
        for e in v:
            k=sum(1 for i in fertig[(l,s)].values() if str(P[i]['idExpansion'])==e)
            if k>heim2.get(e,(0,))[0] : heim2[e]=(k,l,s)
nr={(s,p[0]):p for s,v in neu.items() for p in v}
for e,(k,l,s) in heim2.items():
    if k<len(byE[e])*.35 and e not in('1605','4257'): print('zu wenig',e,s,k,len(byE[e])); continue
    st=next(x for x in KA[l] if x['id']==s); off=C.Counter(namen(l,c) for (a,b),v in paar.items() if a==l and e in v for q in KA[l] if q['id']==b for c in q['c'] if fest(c) not in fertig[(l,b)]); unb=off.pop('',0); q=C.Counter()
    for p in byE[e]:
        if p['idProduct'] in alle: continue
        x=nr.get((s,p['idProduct'])); m=mc.get((l,e,p['idMetacard']))
        if x and x[1]: rest.append((l,s,p['idProduct'],p['name'],p['idMetacard'],'nummer',x[1],x[3],x[4])); continue
        k_=pn(p); q[k_]+=1
        if q[k_]<=off[k_]: art='unklar'
        elif m: art='zweit'
        else: art='neu'
        rest.append((l,s,p['idProduct'],p['name'],p['idMetacard'],art,sorted({a[1] for a in m},key=nn) if m else '',x[3] if x else '',''))
json.dump(rest,open('rest.json','w'),ensure_ascii=False)
z=C.Counter((r[0],r[5]) for r in rest); print(z)
zs=C.Counter((r[0],r[1],r[5]) for r in rest if r[5]!='zweit'); print(zs.most_common(90))
