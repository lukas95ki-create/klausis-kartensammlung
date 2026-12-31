import json,re,os,glob,urllib.request as u,collections as C
from concurrent.futures import ThreadPoolExecutor as TP
B='/tmp/claude-0/s/866578010529/scratchpad/'; D=B+'rar/t/cards-database-master/'
K=json.load(open(B+'gap/kat.json')); M=json.load(open(B+'gap/miss.json')); I=json.load(open(B+'gap/img.json'))
def ok(url):
    for _ in range(3):
        try: u.urlopen(u.Request(url,method='HEAD',headers={'User-Agent':'set-check/1'}),timeout=20); return True
        except u.HTTPError as e:
            if e.code in(403,404): return False
        except Exception: pass
    return False
kpat={}
for s in K['ko']:
    p=[c[2].rsplit('_',1)[0] for c in s['c'] if c[2][:1]=='k' and '_' in c[2]]
    if p: kpat[s['id']]=C.Counter(p).most_common(1)[0][0]
jobs=[(s,n) for s in M['ja'] for n,_,_ in M['ja'][s] if s in kpat]
kr=dict(zip(jobs,TP(12).map(lambda x:ok('https://pokemoncard.co.kr/public-assets/home/data/cards.image_www/data/wmimages/%s_%s.webp'%(kpat[x[0]][1:],x[1])),jobs)))
KO={'|'.join(j):kpat[j[0]]+'_'+j[1] for j in jobs if kr[j]}
print('koreanische Bilder',len(KO),'von',len(jobs),C.Counter(k.split('|')[0] for k in KO).most_common(12))
def card(f):
    t=open(f,encoding='utf8').read(); g=lambda r:(re.search(r,t) or [0,''])[1]
    return dict(ill=g(r'illustrator:\s*"([^"]*)"').lower().replace('　',' '),hp=g(r'\bhp:\s*(\d+)'),rar=g(r'\n\s*rarity:\s*"([^"]*)"'),dex=tuple(sorted(re.findall(r'\d+',g(r'dexId:\s*\[([^\]]*)\]')))),dmg=tuple(sorted(re.sub(r'\D','',x) for x in re.findall(r'damage:\s*([^,\n]+)',t))),tt=g(r'trainerType:\s*"([^"]*)"'),en=(re.search(r'name:\s*\{[^}]*?\ben:\s*(["\'])(.*?)\1',t,re.S) or [0,0,''])[2],cat=g(r'category:\s*"([^"]*)"'),stage=g(r'stage:\s*"([^"]*)"'))
E=[]
eimg={s['id'].lower():{re.sub(r'^([A-Za-z]*)0*(?=\d)',r'\1',str(c[0])).lower():c for c in s['c']} for s in K['en']}
for sf in glob.glob(D+'data/S*/*.ts')+glob.glob(D+'data/Mega Evolution/*.ts'):
    m=re.search(r'\bid:\s*["\']([^"\']+)',open(sf,encoding='utf8').read()); d=sf[:-3]
    if not m or not os.path.isdir(d): continue
    for f in os.listdir(d):
        c=eimg.get(m[1].lower(),{}).get(re.sub(r'^([A-Za-z]*)0*(?=\d)',r'\1',f[:-3]).lower())
        if c and c[2]: x=card(d+'/'+f); x.update(id=m[1]+'|'+f[:-3],img=c[2],sm=sf.split('/')[-2]); E.append(x)
print(len(E),C.Counter(x['rar'] for x in E).most_common(30))
J=[]
for s,l in M['ja'].items():
    for n,t,f in l: x=card(f); x.update(id=s+'|'+n,ja=t); J.append(x)
print(C.Counter(x['rar'] for x in J))
json.dump([KO,E,J],open('ers.json','w'),ensure_ascii=False)
