import json,re,collections as C,sys
sys.path.insert(0,'/tmp/claude-0/s/866578010529/scratchpad/cm'); from nam import low,cm
B='/tmp/claude-0/s/866578010529/scratchpad/'
de,ja,sp=json.load(open(B+'cm/nam.json')); P=json.load(open(B+'cm/products_singles_6.json'))['products']; N=json.load(open(B+'cm/products_nonsingles_6.json'))['products']
K=json.load(open(B+'gap/kat.json')); rows,ids=json.load(open(B+'cm/map1.json')); SI={int(k):v for k,v in json.load(open(B+'cm/setids.json')).items()}
byE=C.defaultdict(list); [byE[p['idExpansion']].append(p) for p in P]
nm=C.defaultdict(list); [nm[x['idExpansion']].append(x['name']) for x in N]
def en(l,c):
    o=c[3] if len(c)>3 else ''; n=c[1]
    if l=='en': return low(n)
    if l=='de': return low(de.get(low(n),n))
    if o and low(o) in ja: return low(ja[low(o)])
    if low(n) in ja: return low(ja[low(n)])
    return low(de.get(low(n),n))
sets=[(l,s['id'],C.Counter(en(l,c) for c in s['c']),s) for l in ('en','de','ja','ko','zh','tw') for s in K[l]]
best={}
for e,l in byE.items():
    q=C.Counter(cm(p['name']) for p in l); c=[]
    for lg,i,m,s in sets:
        if lg in('de','ko','tw'): continue
        k=sum((q&m).values())
        if k: c.append((2*k/(len(l)+sum(m.values())),k/len(l),k,lg,i))
    best[e]=sorted(c,reverse=True)[:3]
out={}
for e,l in byE.items():
    code=next((m[1] for x in nm[e] if (m:=re.match(r'(C[SB]\w*C|151C):',x))),'')
    out[e]=dict(n=len(l),mapped=sum(str(p['idProduct']) in ids for p in l),ts=SI.get(e),best=best[e],code=code,nm=min(nm[e],key=len) if nm[e] else '',d=min((p['dateAdded'][:10] for p in l)),sample=[p['name'][:32] for p in l[:3]])
json.dump(out,open('exp.json','w'),ensure_ascii=False)
a=[e for e in out if out[e]['ts']]; r=[e for e in out if e not in a]
strong=[e for e in r if best[e] and best[e][0][0]>.72]; weak=[e for e in r if e not in strong]
print('Set-Id',len(a),'| Inhalt passt',len(strong),sum(out[e]['n'] for e in strong),'| offen',len(weak),sum(out[e]['n'] for e in weak))
for e in sorted(weak,key=lambda e:-out[e]['n']): o=out[e]; print(e,o['n'],'|',o['nm'][:42],'|',' '.join(f"{b[3]}/{b[4]}:{b[0]:.2f}/{b[1]:.2f}" for b in o['best'][:2]),'|',o['d'],'|',o['sample'][0])
