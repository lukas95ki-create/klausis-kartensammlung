import json,re,glob,os,collections as C
P,W,A,K=json.load(open('r.json')); fix=json.load(open('kofix.json'))
pat=re.compile(r'gengar|ゲンガー|팬텀|耿鬼',re.I); ids={l:{s['id'] for s in K[l]} for l in K}
for l in K:
    x=[(s['id'],c) for s in K[l] for c in s['c'] if pat.search(' '.join(map(str,[c[1],c[3] if len(c)>3 else '',c[2] or ''])))]
    print(l,len(x),C.Counter(c[1] for _,c in x).most_common(9), sum(1 for s in K[l] for c in s['c'] if not c[1]))
E=[]
for base in('data','data-asia'):
    for f in glob.glob(f't/*/{base}/*/*/*.ts'):
        if 'Pocket' in f: continue
        s=open(f,encoding='utf8').read(); m=re.search(r'name:\s*\{(.*?)\n\t?\s*\}',s,re.S); nm=m[1] if m else ''
        if not pat.search(nm): continue
        d=os.path.dirname(f); q=open(d+'.ts',encoding='utf8').read(); i=re.search(r'\bid:\s*["\']([^"\']+)',q)[1]
        names=dict(re.findall(r"""["']?([\w-]+)["']?:\s*["'](.*?)["'],?\s*(?:\n|$)""",nm)); E.append((base,d.split('/')[3],i,os.path.basename(f)[:-3],names))
for b in('data','data-asia'):
    x=[e for e in E if e[0]==b]; print(b,len(x)); 
    for e in sorted(x,key=lambda e:e[2]):
        langs={'de':'de','en':'en','ja':'ja','ko':'ko','zh-tw':'tw','zh-cn':'zh'}
        print(e[1],e[2],e[3],{langs[k]:v for k,v in e[4].items() if k in langs},'NEU:',[langs[k] for k in e[4] if k in langs and e[2] not in ids[langs[k]]])
pp=[]
for f in glob.glob('p/*/cards/en/*.json'):
    for c in json.load(open(f)):
        if 'gengar' in c['name'].lower(): pp.append((os.path.basename(f)[:-5],c['number'],c['name'],c.get('rarity')))
print(len(pp),pp)
