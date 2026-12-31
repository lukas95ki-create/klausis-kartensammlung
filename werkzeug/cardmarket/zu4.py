import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from zu3 import *
paar[('en','sma')]=['2514']; paar[('de','sma')]=['2514']

import glob,os
D='../rar/t/cards-database-master/data/'; DIR={}
for d in glob.glob(D+'*/*/'): DIR.setdefault(low(os.path.basename(d[:-1])),d)
def att(s,c):
    d=DIR.get(low(s['n'])); 
    if not d: return None
    for n in (str(c[0]),str(c[0]).lstrip('0'),str(c[0]).zfill(3),str(c[0]).zfill(2)):
        if os.path.exists(d+n+'.ts'):
            t=open(d+n+'.ts',encoding='utf8').read(); t=t[t.find('stage'):] if 'stage' in t else ''
            return [low(x) for x in re.findall(r'name:\s*\{\s*en:\s*"([^"]*)"',t)]
def klammer(p):
    m=re.search(r'\[([^\]]*)\]?$',p['name']); return [low(x) for x in m[1].split('|')] if m and not re.fullmatch(r'(GL|G|FB|C|4|E4)',m[1]) else []
g4=lambda x: re.sub(r'(e?4)(lvx)?$','',g(x))
# Probe: ist die Standardkarte immer der älteste Eintrag mit gleichem Namen und gleichen Angriffen?
ja_=nein=0
for (l,s),F in list(fertig.items()):
    if l!='en': continue
    for v in F.values():
        q=[p['idProduct'] for p in byE[str(P[v]['idExpansion'])] if p['idMetacard']==P[v]['idMetacard']]
        if len(q)>1: ja_+=v==min(q); nein+=v!=min(q)
print('Standard = ältester',ja_,'nicht',nein)
z4=C.Counter()
for l in ('en','de'):
    for s in KA[l]:
        F=fertig[(l,s['id'])]; off=[c for c in s['c'] if fest(c) not in F]
        if not off: continue
        en=next((x for x in KA['en'] if x['id']==s['id']),None); ec={nn(c[0]):c for c in en['c']} if en else {}
        if l=='de':
            for c in off:
                q=ec.get(nn(c[0])); v=q and fertig[('en',s['id'])].get(fest(q))
                if v: F[fest(c)]=v; belegt['de'].add(v); z4['de über en']+=1
            continue
        for c in sorted(off,key=num):
            a=att(s,c); n=g4(low(c[1])); k=[]
            for e in paar.get((l,s['id']),[]):
                if e not in heim and s['id'] not in('sma','bog'): continue
                for p in byE[e]:
                    if p['idProduct'] in belegt['en']: continue
                    m=g4(cm(p['name'])) 
                    if not (m==n or gleich_(m,n)): continue
                    b=klammer(p); ueb=len(set(a or [])&set(b)); 
                    if a and b and not ueb: continue
                    k.append((-ueb,p['idProduct']))
            if k: k.sort(); F[fest(c)]=k[0][1]; belegt['en'].add(k[0][1]); z4['en über Angriffe' if k[0][0] else 'en über Namen']+=1
print(z4); print({l:(sum(len(v) for (a,_),v in fertig.items() if a==l),sum(len(s['c']) for s in KA[l])) for l in ('en','de','ja')})
print([(s['id'],c[0],c[1]) for s in KA['en'] for c in s['c'] if fest(c) not in fertig[('en',s['id'])]][:40])
print([(s['id'],sum(1 for c in s['c'] if fest(c) not in fertig[('ja',s['id'])])) for s in KA['ja'] if sum(1 for c in s['c'] if fest(c) not in fertig[('ja',s['id'])])>3])
