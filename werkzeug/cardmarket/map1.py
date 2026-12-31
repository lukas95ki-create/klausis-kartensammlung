import json,re,os,glob,collections as C
B='/tmp/claude-0/s/866578010529/scratchpad/'; D=B+'rar/t/cards-database-master/'
P=json.load(open(B+'cm/products_singles_6.json'))['products']; N=json.load(open(B+'cm/products_nonsingles_6.json'))['products']
byE=C.defaultdict(list); 
for p in P: byE[p['idExpansion']].append(p)
nm=C.defaultdict(list)
for x in N: nm[x['idExpansion']].append(x['name'])
def ename(e):
    l=nm.get(e,[]); 
    if not l: return ''
    l=sorted(l,key=len); return re.sub(r' (Booster|Elite|Theme|Box|Pack|Sleeved|Blister|Bundle|Deck).*','',l[0])
ids={}; setn={}
for base in ('data','data-asia'):
    for sf in glob.glob(D+base+'/*/*.ts'):
        if 'Pocket' in sf: continue
        t=open(sf,encoding='utf8').read(); m=re.search(r'\bid:\s*["\']([^"\']+)',t); d=sf[:-3]
        if not m or not os.path.isdir(d): continue
        sid=(m[1],base=='data'); q=re.search(r'\b(?:en|ja):\s*["\']([^"\']+)',t); setn[sid]=q and q[1]
        for f in os.listdir(d):
            if f.endswith('.ts'):
                for i in set(re.findall(r'cardmarket:\s*(\d+)',open(d+'/'+f,encoding='utf8').read())): ids.setdefault(int(i),[]).append((m[1],f[:-3],base=='data'))
have={p['idProduct'] for p in P}; print('Produkte',len(P),'zugeordnet',sum(p['idProduct'] in ids for p in P),'ids in DB',len(ids),'davon nicht in Liste',len(set(ids)-have))
rows=[]
for e,l in byE.items():
    v=C.Counter((s,w) for p in l for s,n,w in ids.get(p['idProduct'],[])); k=sum(p['idProduct'] in ids for p in l)
    rows.append((e,len(l),k,v.most_common(2),ename(e),min(p['idProduct'] for p in l),l[len(l)//2]['name'][:40]))
full=[r for r in rows if r[2]>=.95*r[1]]; part=[r for r in rows if 0<r[2]<.95*r[1]]; none=[r for r in rows if r[2]==0]
print('ganz',len(full),sum(r[1] for r in full),'| teilweise',len(part),sum(r[1]-r[2] for r in part),'offen | gar nicht',len(none),sum(r[1] for r in none))
print('\nTEIL'); [print(r) for r in sorted(part,key=lambda r:r[2]-r[1])[:45]]
print('\nNICHT'); [print(r[0],r[1],'|',r[4],'|',r[5],'|',r[6]) for r in sorted(none,key=lambda r:-r[1])]
json.dump([rows,{str(k):v for k,v in ids.items()}],open('map1.json','w'))
