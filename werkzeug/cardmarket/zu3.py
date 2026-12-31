import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from zu2 import *
import bau1; from bau1 import entries,align,W as WW
JS=json.load(open('ja_seiten.json')); PR={'SP':'S-P','SMP':'SM-P','SVP':'SV-P','MP':'M-P','XYP':'XY-P','JP-BW-P':'BW-P','JP-PCG-P':'PCG-P','JP-DP-P':'DP-P','JP-DPt-P':'DPt-P','JP-PLAY':'PLAY'}
IDX={s['id']:{nn(str(c[0]).split('/')[0]):c for c in s['c']} for s in KA['ja']}
neu={}; umg=0; z=C.Counter(); wider=[]
def teil(e,s):
    if s in PR: return [x for _,l in entries(PR[s]+' Promotional cards (TCG)') for x in l]
    q,t,w=JS.get(e,(None,)*3)
    if not w: return []
    WW[t]=w; S_=entries(t); b=C.Counter(pn(p) for p in byE[e]); best=(0,None)
    for h,l in S_:
        a=C.Counter(g(low(x[1])) for x in l); k=2*sum((a&b).values())/(sum(a.values())+sum(b.values()) or 1)
        if k>best[0]: best=(k,l)
    return best[1] if best[0]>.6 else []
for (l,s),v in paar.items():
    if l!='ja' or s not in IDX: continue
    for e in v:
        if e not in heim or heim[e][0]!='ja' or s not in heim[e][1]: continue
        if len(heim[e][1])>1 and s not in PR: continue
        en=teil(e,s); 
        if not en: continue
        F=fertig[('ja',s)]; R=align(byE[e],en); offen_=[p for p in byE[e] if p['idProduct'] not in belegt['ja']]; n=0
        inv={}
        # stimmt die Reihenfolge der Liste mit dem überein, was schon sicher ist?
        ok=bad=0; rk={v:k for k,v in F.items()}
        for p in byE[e]:
            i=R.get(p['idProduct'])
            if i is None or i<0 or not en[i][0] or p['idProduct'] not in rk: continue
            nr=nn(en[i][0].split('/')[0]); c=IDX[s].get(nr)
            if c is None: continue
            if fest(c)==rk[p['idProduct']]: ok+=1
            else: bad+=1
        add=[]
        for p in offen_:
            i=R.get(p['idProduct'])
            if i is None or i<0: continue
            nr=nn(en[i][0].split('/')[0]) if en[i][0] else ''
            if nr and nr in IDX[s]:
                c=IDX[s][nr]; m=namen('ja',c)
                if fest(c) in F or fest(c) in inv: continue
                if m and not (m==pn(p) or gleich_(m,pn(p))): wider.append((s,nr,c[1],p['name'][:25])); continue
                F[fest(c)]=p['idProduct']; belegt['ja'].add(p['idProduct']); inv[fest(c)]=1; n+=1
            else: add.append((p['idProduct'],en[i][0],en[i][1],en[i][2],en[i][3]))
        z['zugeordnet']+=n; neu[s]=add; print(s,e,'Liste',len(en),'CM',len(byE[e]),'Kat',len(IDX[s]),'Probe',ok,bad,'neu zugeordnet',n,'fehlt mit Nummer',sum(1 for a in add if a[1]),'ohne',sum(1 for a in add if not a[1]),[(a[1],a[2][:16]) for a in add[:5]])
print(z,len(wider),wider[:20])
