import json,glob,re,os,subprocess,collections as C
js="globalThis.window=globalThis;const fs=require('fs');for(const l of ['de','en','ja','ko','zh','tw'])(0,eval)(fs.readFileSync('/home/user/klausis-kartensammlung/katalog/'+l+'.js','utf8'));process.stdout.write(JSON.stringify(KATALOG))"
K=json.loads(subprocess.check_output(['node','-e',js]))
P={}
for f in glob.glob('p/*/cards/en/*.json'): P[os.path.basename(f)[:-5].lower()]={c['number'].lstrip('0'):c.get('rarity') for c in json.load(open(f))}
print(C.Counter(r for d in P.values() for r in d.values()).most_common())
T={}
for base in ('data','data-asia'):
    for f in glob.glob(f't/*/{base}/*/*/*.ts'):
        s=open(f,encoding='utf8').read(); m=re.search(r'^\s*rarity:\s*["\']([^"\']+)',s,re.M)
        d=os.path.dirname(f)
        if d not in T: 
            q=open(d+'.ts',encoding='utf8').read() if os.path.exists(d+'.ts') else ''; i=re.search(r'\bid:\s*["\']([^"\']+)',q); T[d]=((base[4:] or 'w'),i[1] if i else os.path.basename(d),{})
        T[d][2][os.path.basename(f)[:-3].lstrip('0')]=m[1] if m else None
W={i:x for b,i,x in T.values() if b=='w'}; A={i:x for b,i,x in T.values() if b!='w'}
def pid(s):
    m=re.match(r'^(sv|swsh|sm|xy|me)0*(\d+)(\.5)?(\w*)$',s); a=[s]
    if m: a+=[m[1]+m[2]+('pt5' if m[3] else '')+m[4]]
    a+={'2021swsh':['mcd21'],'2022swsh':['mcd22'],'2019sm':['mcd19'],'2018sm':['mcd18'],'2017sm':['mcd17'],'cel25cc':['cel25c'],'swsh4.5sv':['swsh45sv'],'swsh4.5':['swsh45'],'sm3.5':['sm35'],'sm7.5':['sm75'],'30th':['30th']}.get(s,[]); return [x for x in a if x in P]
for l in K:
    n=g=0;bad=[]
    for s in K[l]:
        h=0
        for c in s['c']:
            k=str(c[0]).lstrip('0');r=None
            if l in('de','en'):
                for p in pid(s['id']): r=r or P[p].get(k)
                r=r or W.get(s['id'],{}).get(k)
            else: r=A.get(s['id'],{}).get(k)
            if r=='None': r=None
            n+=1;h+=bool(r)
        g+=h
        if h<len(s['c'])*.8: bad.append(f"{s['id']}:{h}/{len(s['c'])}")
    print(l,g,n,' '.join(bad))
json.dump([P,W,A,K],open('r.json','w'))
