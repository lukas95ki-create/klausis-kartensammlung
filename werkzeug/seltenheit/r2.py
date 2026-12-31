import json,re,numpy as np,collections as C
exec(open('r1.py').read().split("for l in K:")[0].split("print(C.Counter")[0]); P2,W,A,K=json.load(open('r.json')); P=P2
exec("def pid"+open('r1.py').read().split("def pid")[1].split("for l in K:")[0])
R='/home/user/klausis-kartensammlung/scan/'
# Kürzel nach Seltenheit; Reihenfolge = häufig -> selten
M={'Common':'C','Uncommon':'U','Rare':'R','Rare Holo':'H','Holo Rare':'H','Trainer Gallery Rare Holo':'TG','Promo':'PR','Classic Collection':'CC','Rare Shining':'SH','Rare Prism Star':'PS','Rare BREAK':'BR','Amazing Rare':'A','Rare Amazing':'A','Radiant Rare':'K','ACE SPEC Rare':'ACE','Rare ACE':'ACE','Double Rare':'RR','Double rare':'RR','Rare Holo EX':'RR','Rare Holo GX':'RR','Rare Holo V':'RR','Holo Rare V':'RR','Rare Holo VMAX':'RRR','Holo Rare VMAX':'RRR','Rare Holo VSTAR':'RRR','Holo Rare VSTAR':'RRR','Triple Rare':'RRR','Rare Ultra':'SR','Ultra Rare':'SR','Illustration Rare':'AR','Illustration rare':'AR','Character Rare':'CHR','Character Super Rare':'CSR','Rare Shiny':'S','Shiny Rare':'S','Shiny rare':'S','Shiny rare V':'SSR','Shiny rare VMAX':'SSR','Rare Shiny GX':'SSR','Shiny Ultra Rare':'SSR','Special Illustration Rare':'SAR','Special illustration rare':'SAR','Rare Rainbow':'HR','Hyper Rare':'UR','Hyper rare':'UR','Rare Secret':'UR','Secret Rare':'UR','Mega Hyper Rare':'MUR','Black White Rare':'BWR','Pikachu Rare':'PIK','Futuristic Rare':'FUT','MEGA_ATTACK_RARE':'MA','Mega Attack Rare':'MA'}
seen=C.Counter()
def base(l,s,c):
    k=str(c[0]).lstrip('0');r=None
    if l in('de','en'):
        for p in pid(s['id']): r=r or P[p].get(k)
        r=r or W.get(s['id'],{}).get(k)
    else: r=A.get(s['id'],{}).get(k)
    if r in(None,'None'): return None
    if r not in M: seen[r]+=1; return None
    return M[r]
B={l:{f"{s['id']}|{c[7] if len(c)>7 and c[7] else c[0]}":base(l,s,c) for s in K[l] for c in s['c']} for l in K}
print('unbekannt',seen); 
def idx(l):
    b=open(R+l+'.bin','rb').read(); n,D=np.frombuffer(b,np.int32,2); V=np.frombuffer(b[-n*D:],np.int8).reshape(n,D).astype(np.float32); V/=np.linalg.norm(V,axis=1,keepdims=True)
    return [f'{s}|{k}' for s,cs in json.load(open(R+l+'.json')) for k in cs.split('\n')],V
ek,EV=idx('en'); ok=np.array([bool(B['en'].get(k)) for k in ek]); ek=[k for k,o in zip(ek,ok) if o]; EV=EV[ok]
N={}
for l in ('ja','ko','zh','tw'):
    k,V=idx(l); s=np.empty(len(k)); a=np.empty(len(k),int)
    for i in range(0,len(k),2000): q=V[i:i+2000]@EV.T; a[i:i+2000]=q.argmax(1); s[i:i+2000]=q.max(1)
    N[l]={x:(ek[j],float(t)) for x,j,t in zip(k,a,s)}
    print(l,'ähnlich >',{t:round(float((s>t).mean()),2) for t in (.7,.8,.85,.9,.95)})
json.dump([B,N],open('b.json','w'))
prem=set('RR RRR SR AR SAR UR HR S SSR K A ACE CHR CSR MUR BWR'.split())
for t in (.7,.8,.85,.9):
    c=C.Counter();bad=C.Counter()
    for l in('ja','ko'):
        for k,(e,s) in N[l].items():
            x,y=B[l].get(k),B['en'][e]
            if x and s>t and y in prem: c[x==y]+=1; bad[(x,y)]+=x!=y
    print(t,dict(c),round(c[True]/sum(c.values()),3),bad.most_common(9))
print(C.Counter(c[5] for s in K['zh'] for c in s['c'] if len(c)>5).most_common(30))
