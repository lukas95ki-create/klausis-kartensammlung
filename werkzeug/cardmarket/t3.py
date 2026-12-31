import json,re,sys,collections as C
sys.path.insert(0,'../cm'); from nam import cm,low
S='../cm/'; W=json.load(open('wiki.json')); L=json.load(open(S+'left.json'))
P=C.defaultdict(list); [P[str(p['idExpansion'])].append(p) for p in json.load(open(S+'products_singles_6.json'))['products']]
N=C.defaultdict(list); [N[str(p['idExpansion'])].append(p['name']) for p in json.load(open(S+'products_nonsingles_6.json'))['products']]
def plain(x):
    x=re.sub(r"'''.*?'''|<small>.*?</small>|<!--.*?-->",'',x)
    x=re.sub(r'\{\{TCG ID\|[^|}]*\|([^|}]*)\|[^|}]*\|([^}]*)\}\}',r'\2',x); x=re.sub(r'\{\{TCG ID\|[^|}]*\|([^|}]*)(\|[^}]*)?\}\}',r'\1',x)
    x=re.sub(r'\[\[[^|\]]*\|([^\]]*)\]\]',r'\1',x); x=re.sub(r'\[\[([^\]]*)\]\]',r'\1',x)
    for a,b in (('TCGV-UNION','V-UNION'),('TCGVMAX','VMAX'),('VSTAR','VSTAR'),('TCGV','V'),('TCGGX','GX'),('GX','GX'),('EX','EX'),('ex','ex'),('TCGex','ex'),('TCGEX','EX'),('BREAK','BREAK'),('LV.X','LV.X'),('Prism Star','Prism Star'),('TCG Star','Star'),('Star','Star'),('Delta Species','Delta Species')): x=re.sub(r'\{\{'+re.escape(a)+r'(\|[^}]*)?\}\}',' '+b,x,flags=re.I)
    x=re.sub(r'\{\{(?:TCG|tcg|e|TT|tt|m|a|p|DL)\|([^|}]*)(\|[^}]*)?\}\}',r'\1',x); x=re.sub(r'\{\{([^|}]*)\}\}',r' \1',x); x=re.sub(r'<[^>]+>','',x)
    return re.sub(r'\s+',' ',x).strip()
def split(t): # Felder einer Vorlage auf oberster Ebene
    o=[];d=0;a=''
    i=0
    while i<len(t):
        two=t[i:i+2]
        if two in('{{','[['): d+=1; a+=two; i+=2; continue
        if two in('}}',']]'): d-=1; a+=two; i+=2; continue
        if t[i]=='|' and d==0: o.append(a); a=''
        else: a+=t[i]
        i+=1
    return o+[a]
def lists(t):
    secs=[];cur=None;head=''
    for z in t.split('\n'):
        m=re.match(r'=+\s*(.*?)\s*=+\s*$',z)
        if m: head=plain(m[1])
        if re.match(r'\s*\{\{(?:[\w\s]*/)?[\w\s/]*header',z) or re.search(r'^\s*\{\{(?:Setlist|Halfdecklist|Decklist)/\w*header',z): cur=[]; h=re.search(r'title=([^|}]*)',z); secs.append((head,(h[1] if h else ''),cur))
        m=re.match(r'\s*\{\{(?:Setlist|[Hh]alfdecklist|[Dd]ecklist|\w+list)/\w*entry\w*\|(.*)\}\}\s*$',z)
        if m:
            f=split(m[1]); 
            if cur is None: cur=[]; secs.append((head,'',cur))
            if re.match(r'^[\w./–—-]+$|^\{\{',f[0]) and ('TCG ID' in m[1] or '[[' in m[1] or len(f)>2):
                k=next((x for x in f if 'TCG ID' in x or '[[' in x or 'TCG|' in x),f[1] if len(f)>1 else ''); 
                nr=re.sub(r'\{\{[^}]*\}\}','',f[0]).strip(); 
                if f[0].isdigit() and k and '/' not in f[0] and len(f[0])<2 and 'Decklist' in z: nr=''
                cur.append((nr,plain(k)))
    return [x for x in secs if x[2]]
D={t:lists(x) for t,x in W.items()}; D={t:x for t,x in D.items() if x}
def rel(t):
    m=re.search(r'\|\s*release\s*=\s*(.*)',W[t]); return plain(m[1]) if m else ''
if __name__=='__main__':
    print(len(D),sum(len(s[2]) for x in D.values() for s in x)); out={}
    cand=[]
    for t,x in D.items():
        a=C.Counter(low(n) for s in x for _,n in s[2]); cand.append((t,None,a))
        if len(x)>1:
            for i,s in enumerate(x): cand.append((t,i,C.Counter(low(n) for _,n in s[2])))
    for e,x in L.items():
        if x['t']: continue
        b=C.Counter(cm(p['name']) for p in P[e] if not re.search('code card',p['name'],re.I)); n=sum(b.values()); r=[]
        if not n: continue
        for t,i,a in cand:
            k=sum((a&b).values())
            if k: r.append((round(2*k/(n+sum(a.values())),2),round(k/n,2),t,i,sum(a.values())))
        r.sort(key=lambda y:(-y[0],-y[1])); out[e]=r[:4]; print(e,n,(N[e] or ['-'])[0][:38],'=>',' | '.join(f"{y[0]}/{y[1]} {y[2]}{'' if y[3] is None else '#'+str(y[3])}({y[4]})" for y in r[:2]))
    json.dump(out,open('match.json','w'),ensure_ascii=False)
