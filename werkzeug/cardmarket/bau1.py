import json,re,sys,collections as C,concurrent.futures as F
sys.path.insert(0,'.'); import tab,t3; from t3 import W,P,L,plain,split,cm,low
def entries(t):
    secs=[];cur=None
    for z in W[t].split('\n'):
        if re.match(r'^\s*\{\{(?:Setlist|[Hh]alfdecklist|[Dd]ecklist|\w+list)/\w*header',z): cur=[]; h=re.search(r'title=([^|}]*)',z); secs.append((h[1] if h else '',cur)); continue
        m=re.match(r'\s*\{\{(?:Setlist|[Hh]alfdecklist|[Dd]ecklist|\w+list)/\w*entry\w*\|(.*)\}\}\s*$',z)
        if not m: continue
        if cur is None: cur=[]; secs.append(('',cur))
        f=split(m[1]); deck='ecklist' in z.split('|')[0] and 'alfdeck' not in z
        i=next((i for i,x in enumerate(f) if re.search(r'\{\{TCG ID\||\[\[(?!Image|File)[^\]]*\]\]|\{\{TCG\|',re.sub(r'\[\[(Image|File)[^\]]*\]\]','',x))),None)
        if i is None: continue
        k=f[i]; b=re.sub(r'\[\[(?:Image|File)[^\]]*\]\]','',k); x=re.search(r'\{\{TCG ID\|([^|}]*)\|([^|}]*)\|([^|}]*)',b); y=re.search(r'\[\[([^|\]]*)',b)
        link=f'{x[2]} ({x[1]} {x[3]})' if x else y[1] if y else ''
        nr=re.sub(r'\[\[[^\]]*\]\]|\{\{[^}]*\}\}|<[^>]*>|&nbsp;','',f[0]).strip() if i else ''
        if deck and re.fullmatch(r'\d{1,2}',nr): nr=''
        if not re.fullmatch(r"[\w./ -]{1,14}",nr) or not re.search(r'\d',nr): nr=''
        cur.append((nr,plain(re.sub(r'\{\{SP\|[^}]*\}\}','',b)),link,[plain(y) for y in f[i+1:]]))
    return secs
def seite(p):
    o=[]
    for t in (p or '').split('|'):
        if not t: continue
        t,_,i=t.partition('#'); s=entries(t)
        if i: s=s[int(i):int(i)+1]
        for _,l in s: o+=l
    return o
def nm(x): return re.sub(r'ttgx$','gx',low(x))
def grob(x): return re.sub(r'deltaspecies|delta|prismstar|primestar|(?<=.)star$|lvx$|^basic|gl$|sp$|(?<=.)m$','',nm(x))
def sehrgrob(x):
    x=re.sub(r"''.*?''|\(.*?\)|\bLv\.\s?\d+|\s-\s(Professor|Giovanni|Cyrus|Lysandre|Ghetsis|Corbeau|Archie|Maxie|Guzma|Volo).*$|Team Flare (Hyper )?Gear|Gold Star|\{\{.*?\}\}",'',x); x=re.sub(r'^M(?=[A-Z])','M ',x)
    x=re.sub(r'\s*(Sandy|Plant|Trash) Cloak|\s*(East|West) Sea','',x)
    return re.sub(r'(tera)?(ex|gx|tt|teraex|megaex)+$|(?<=.)(gl|c|g|m|fb)$','',grob(x)) or x
def align(pr,en):
    use=[False]*len(en); R={}; 
    for f,g in ((cm,nm),(lambda s:grob(re.sub(r'\s*\[[^\]]*\|[^\]]*\]$|\bLv\.\s?\d+','',s)) if 0 else (lambda s:grob(cm(s))),grob),(lambda s:sehrgrob(re.sub(r'\s*\[(?!GL)[^\]]*\]?$','',s)),sehrgrob)):
        D=C.defaultdict(list)
        for i,(n,b,l,_) in enumerate(en):
            if not use[i]: D[g(b)].append(i)
        for p in pr:
            if p['idProduct'] in R: continue
            q=D.get(f(p['name']))
            if q: i=q.pop(0); use[i]=True; R[p['idProduct']]=i
    # gleiche Karte mehrmals gelistet (Decks): letzte gleiche nehmen
    for p in pr:
        if p['idProduct'] in R: continue
        c=[i for i,x in enumerate(en) if grob(x[1])==grob(cm(p['name']))] or [i for i,x in enumerate(en) if sehrgrob(x[1])==sehrgrob(re.sub(r'\s*\[(?!GL)[^\]]*\]?$','',p['name']))]
        if c: R[p['idProduct']]=~c[0]
    return R
if __name__=='__main__':
    out={}; miss=0; tot=0; T=set()
    for e,x in tab.A.items():
        pr=sorted([p for p in P[e] if not re.search('code card',p['name'],re.I)],key=lambda p:p['idProduct']); en=seite(x['p']); R=align(pr,en); r=[]
        for p in pr:
            i=R.get(p['idProduct']); v=en[i if i>=0 else ~i] if i is not None else None
            r.append((p['idProduct'],p['name'],p['idMetacard'],v and v[0],v and v[2],(i if i>=0 else ~i) if i is not None else None,v and v[3])); 
            if v and v[2]: T.add(v[2])
        out[e]=r; u=[p['name'] for p in pr if p['idProduct'] not in R]; tot+=len(pr); miss+=len(u) if x['p'] else 0
        if x['p'] and u: print(e,x['n'][:34],len(pr),'auf Seite',len(en),'offen',len(u),[re.sub(r' \[.*','',y) for y in u[:4]])
    print(tot,'offen',miss,'Links',len(T)); json.dump(out,open('bau1.json','w'),ensure_ascii=False); json.dump(sorted(T),open('links.json','w'),ensure_ascii=False)
