import json,re,sys,collections as C
sys.path[:0]=['.','/home/user/klausis-kartensammlung/werkzeug/cardmarket','../cm']; from kat import *; import nam,tab; from nam import cm
lo=nam.low; de,ja,sp=json.load(open('../cm/nam.json')); rows,ids=json.load(open('../cm/map1.json')); L=json.load(open('../cm/left.json'))
P={}; byE=C.defaultdict(list)
for p in json.load(open('../cm/products_singles_6.json'))['products']:
    P[p['idProduct']]=p
    if not re.search('code card',p['name'],re.I): byE[str(p['idExpansion'])].append(p)
for v in byE.values(): v.sort(key=lambda p:p['idProduct'])
al={'S-P':'SP','SV-P':'SVP','M-P':'MP','SM-P':'SMP'}; KA={l:[s for s in katalog(l) if not re.match(r'cm\d',s['id'])] for l in ('en','de','ja','zh','tw')}
de.update({'schwarzgurt':'Karate Belt','pescryodonv':'Arctovish V'})
def eng(l,c):
    o=lo(c[3]) if len(c)>3 and c[3] else ''; n=lo(c[1])
    if l=='en': return n
    if l=='ja':
        if o in ja: return lo(ja[o])
        if n in ja: return lo(ja[n])
    return lo(de[n]) if n in de else n if l!='zh' or c[1] else ''
g=lambda x: re.sub(r'deltaspecies|delta|goldstar|star$|lvx$|^basic|^pokemon|(ex|gx|v|vmax|vstar|break)$','',x)
pn=lambda p: g(cm(p['name'].split(' - ')[0]))
SP=('ogerpon','urshifu','oakprofessor'); 
def gleich(b,p):
    a=pn(p); b=g(b)
    if not b or a==b or a in b or b in a: return True
    if any(s in a and s in b for s in SP): return True
    if re.search(r'\[[A-Z]+\] Energy|Blend Energy',p['name']) and b.endswith('energy') and a[:4]==b[:4]: return True
    if a.replace('arctic','')[:6]==b[:6] or (a[:5]==b[:5] and len(a)>7): return True
    return ('alpha' in a or 'beta' in a or 'gamma' in a or a.startswith(('imposter','professoroak','teammagmasgroudon','teamaquaskyogre','nidoran')) ) and a[:4] in b[:9]+'impostornidoranprofessor' 
R={}; weg=0
for i,q in ids.items():
    p=P.get(int(i)); 
    if not p: continue
    for s,n,w in q:
        for l in (('en','de') if w else ('ja',)):
            R.setdefault((l,al.get(s,s) if not w else s,nn(n)),[]).append(p)
idx={(l,s['id'],nn(c[0])):(s,c) for l in ('en','de','ja') for s in KA[l] for c in s['c']}
fertig=C.defaultdict(dict); belegt=C.defaultdict(set)
for k,l in R.items():
    if k not in idx: continue
    s,c=idx[k]; e=eng(k[0],c)
    if k[1] in('ex4','pl2','pl3'): ok=[p for p in l if g(cm(p['name']))==g(e)]
    else: ok=[p for p in l if gleich(e,p)]
    weg+=len(l)-len(ok)
    if ok: p=min(ok,key=lambda p:p['idProduct']); fertig[k[:2]][fest(c)]=p['idProduct']; [belegt[k[0]].add(q['idProduct']) for q in ok]

paar=C.defaultdict(list)
for e,x in L.items():
    for t in x['t']: paar[tuple(t)].append(e)
for e,x in tab.M.items():
    for t in x: paar[t]=[e] if t[1] in('SVP','SV9a') else paar[t]+[e]
paar[('ja','neo4')]=['4509']; paar[('ja','SMB')]=['4257']; paar[('ja','S5I')]=['3712']; paar[('ja','M6a')]=['6602']; paar[('ja','SP5')]=['4381']; paar[('ja','S5R')]=['3697']; paar[('ja','SV9a')]=['6037']; paar[('ja','SP3')]=['4173']; paar[('ja','S10b')]=['4786']
fern=C.Counter()
for (l,s_),F in fertig.items():
    v=paar.get((l,s_))
    if not v or l!='ja': continue
    for k,i in list(F.items()):
        if str(P[i]['idExpansion']) not in v: fern[(s_,P[i]['idExpansion'])]+=1; del F[k]
belegt['ja']={i for (l,_),F in fertig.items() if l=='ja' for i in F.values()}
print('fremde Ausgabe',fern.most_common(40))
num=lambda c:int((re.search(r'\d+',str(c[0]).split('/')[0]) or [0])[0])
lern=C.defaultdict(C.Counter); JD={}
istpk=lambda p: '[' in re.sub(r'\[[A-Z]+\]','',p['name'])
def namen(l,c):
    e=eng(l,c)
    if l!='ja': return g(e)
    o=(c[3] if len(c)>3 and c[3] else '') or c[1]
    if low(o) in JD: return JD[low(o)]
    if re.search('[぀-ヿ一-鿿]',e): return ''   # nur japanisch bekannt
    e=g(e)
    return e if e in ALLE or low(o) in ja else ''   # wörtliche Übersetzung, kein echter Kartenname
fremd={}; ALLE={pn(p) for v in byE.values() for p in v}
promo={('ja',x) for x in('XYP','UNN','SVP','SMP','MP','SP','JP-BW-P','JP-PCG-P','JP-PLAY')}|{('en',x) for x in('xyp','smp','swshp','svp','mep','np','dpp','hgssp','bwp','basep')}|{('de',x) for x in('xyp','smp','swshp','svp','mep','dpp')}
def lauf(erst):
    for l in ('en','de','ja'):
        for s in KA[l]:
            F=fertig[(l,s['id'])]
            if (l,s['id']) in promo or len(F)==len(s['c']): continue
            cs=sorted(s['c'],key=lambda c:(num(c) or 999,str(c[0]).endswith('r')))
            for e in paar.get((l,s['id']),[]):
                ps=byE[e]; ihr=set(F.values()); n,m=len(cs),len(ps); pi={p['idProduct']:k for k,p in enumerate(ps)}
                nc=[namen(l,c) for c in cs]; np_=[pn(p) for p in ps]; pk=[istpk(p) for p in ps]; fp=[pi.get(F.get(fest(c)),-1) for c in cs]
                fest_p={x for x in fp if x>=0}; frei=[p['idProduct'] not in belegt[l] for p in ps]
                T=[[0]*(m+1) for _ in range(n+1)]; W_=[[0]*(m+1) for _ in range(n+1)]
                for i in range(1,n+1):
                    a=nc[i-1]; f=fp[i-1]; vor=T[i-1]; z=T[i]; w=W_[i]; hat=fest(cs[i-1]) in F
                    for j in range(1,m+1):
                        if f>=0: sc=9 if f==j-1 else -99
                        elif hat or not frei[j-1]: sc=-99
                        elif a: sc=3 if (a==np_[j-1] or gleich_(a,np_[j-1])) else -99
                        else: sc=.6 if not pk[j-1] else -99
                        b=vor[j-1]+sc; best,wo=vor[j],1
                        if z[j-1]>best: best,wo=z[j-1],2
                        if b>best: best,wo=b,3
                        z[j]=best; w[j]=wo
                i,j=n,m; weg_=[]
                while i and j:
                    if W_[i][j]==3: weg_.append((i-1,j-1)); i-=1; j-=1
                    elif W_[i][j]==1: i-=1
                    else: j-=1
                weg_.reverse(); stark=[(a,b) for a,b in weg_ if nc[a] or fp[a]>=0]; bek=sum(1 for x in nc if x)
                fremd[(l,s['id'],e)]=(len(stark),bek)
                if bek and len(stark)<bek*.5: continue
                if not bek and n!=m: continue
                neu=[(a,b) for a,b in weg_ if nc[a] and fp[a]<0]
                # Unbekannte (nur japanischer Name): zwischen zwei sicheren Karten gleich viele auf beiden Seiten
                ank=[(-1,-1)]+stark+[(n,m)]
                for (a,b),(a2,b2) in zip(ank,ank[1:]):
                    x=[i for i in range(a+1,a2) if not nc[i]]; y=[j for j in range(b+1,b2)]
                    if x and len(x)==a2-a-1 and len(x)==len(y) and all(not pk[j] and frei[j] for j in y):
                        for i,j in zip(x,y):
                            neu.append((i,j)); 
                            if l=='ja': o=cs[i][3] if len(cs[i])>3 and cs[i][3] else cs[i][1]; lern[low(o)][np_[j]]+=1
                for i,j in neu:
                    if fest(cs[i]) in F: continue
                    F[fest(cs[i])]=ps[j]['idProduct']; belegt[l].add(ps[j]['idProduct'])
def gleich_(a,b):
    if a==b: return True
    if len(a)>4 and len(b)>4 and (a in b or b in a): return True
    return any(x in a and x in b for x in SP)
def rest():
    # über den Namen, wenn auf beiden Seiten gleich viele davon übrig sind
    z=C.Counter()
    for l in ('en','de','ja'):
        grp=C.defaultdict(list)
        for s in KA[l]:
            for e in paar.get((l,s['id']),[]):
                a=fremd.get((l,s['id'],e)); 
                if (l,s['id']) in promo or (a and a[0]>=a[1]*.5) or len(paar[(l,s['id'])])==1: grp[e].append(s)
        for e,ss in grp.items():
            a=C.defaultdict(list); b=C.defaultdict(list)
            for p in byE[e]:
                if p['idProduct'] not in belegt[l]: a[pn(p)].append(p)
            for s in ss:
                for c in sorted(s['c'],key=num):
                    if fest(c) not in fertig[(l,s['id'])]: b[namen(l,c)].append((s,c))
            for k,v in b.items():
                q=a.get(k,[])
                if k and q and len(q)==len(v):
                    for (s,c),p in zip(v,q): fertig[(l,s['id'])][fest(c)]=p['idProduct']; belegt[l].add(p['idProduct']); z[l]+=1
    return z
for r in range(3):
    lauf(r); 
    for k,v in lern.items():
        w,n=v.most_common(1)[0]
        if n>=2*(sum(v.values())-n) and n>0: JD[k]=w
    print(r,'Wörterbuch',len(JD),{l:sum(len(v) for (a,_),v in fertig.items() if a==l) for l in ('en','de','ja')})
print(rest()); lauf(3); print(rest())
print({l:(sum(len(v) for (a,_),v in fertig.items() if a==l),sum(len(s['c']) for s in KA[l])) for l in ('en','de','ja')})
json.dump({f'{a}|{b}':v for (a,b),v in fertig.items()},open('fertig2.json','w')); json.dump(JD,open('jd2.json','w'),ensure_ascii=False)
json.dump({'|'.join(k):v for k,v in fremd.items()},open('fremd.json','w'))
import random; random.seed(1); print(random.sample(sorted(JD.items()),25))
alle={l:{v for (a,_),x in fertig.items() if a==l for v in x.values()}|belegt[l] for l in ('en','de','ja')}
E=json.load(open('../cm/exp.json')); N={}
for p in json.load(open('../cm/products_nonsingles_6.json'))['products']: N.setdefault(str(p['idExpansion']),p['name'])
heim={}
for (l,s),v in paar.items():
    if l in('en','ja'):
        for e in v:
            k=sum(p['idProduct'] in alle[l] for p in byE[e])
            if k>=len(byE[e])*.35 or (l,s) in promo: heim.setdefault(e,(l,[]))[1].append(s)
        
print('=== Rest'); rest_=[]
for e,(l,ss) in heim.items():
    fr=[p for p in byE[e] if p['idProduct'] not in alle[l]]
    ka=[s for s in KA[l] if s['id'] in ss]; mc={P[v]['idMetacard'] for s in ka for v in fertig[(l,s['id'])].values()}
    u=[(c[0],c[1]) for s in ka for c in s['c'] if fest(c) not in fertig[(l,s['id'])]]
    zw=[p for p in fr if p['idMetacard'] in mc]; ne=[p for p in fr if p['idMetacard'] not in mc]
    if l=='ja':
        off=C.Counter(namen(l,c) for s in ka for c in s['c'] if fest(c) not in fertig[(l,s['id'])]); q=C.Counter(); ne2=[]
        for p in ne:
            k=pn(p); q[k]+=1
            if q[k]>off[k]: ne2.append(p)
        ne=ne2
    rest_.append((l,e,ss,len(byE[e]),sum(len(s['c']) for s in ka),len(zw),len(ne),len(u),[cm(p['name'])[:18] for p in ne[:6]],u[:4]))
S1=C.Counter()
for r in rest_: S1[r[0],'zweitdruck']+=r[5]; S1[r[0],'neu']+=r[6]; S1[r[0],'ohneCM']+=r[7]
print(S1,len(rest_))
for r in sorted(rest_,key=lambda r:-r[6])[:70]: 
    if r[6]: print(*r)
json.dump(heim,open('heim.json','w')); json.dump({l:sorted(v) for l,v in alle.items()},open('alle2.json','w'))
hz={str(e) for e in heim}; print('ohne Heimat',[(e,len(v),(N.get(e) or v[0]['name'])[:28]) for e,v in byE.items() if e not in hz and e not in tab.A and e not in tab.WEG and not re.match(r'(CS|CBB|30)',N.get(e) or '')])
