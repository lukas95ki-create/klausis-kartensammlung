import json,re,os,glob,collections as C
D='/tmp/claude-0/s/866578010529/scratchpad/rar/t/cards-database-master/'; K=json.load(open('/tmp/claude-0/s/866578010529/scratchpad/gap/kat.json'))
nn=lambda x:re.sub(r'^([A-Za-z]*)0*(?=\d)',r'\1',str(x)).lower()
L={'de':'de','en':'en','ja':'ja','ko':'ko','zh-cn':'zh','zh-tw':'tw'}
have={l:{} for l in K}
for l in K:
    for s in K[l]: have[l].setdefault(s['id'].lower(),set()).update(nn(c[7] if len(c)>7 and c[7] else c[0]) for c in s['c'])
    for s in K[l]: have[l][s['id'].lower()].update(nn(c[0]) for c in s['c'])
def names(t):
    m=re.search(r'\n\s*name:\s*\{(.*?)\n?\s*\}',t,re.S); return dict((a.strip('"\''),b) for a,_,b in re.findall(r'(["\']?[\w-]+["\']?)\s*:\s*(["\'`])(.*?)\2',m[1])) if m else {}
ali={'s-p':'sp','sm-p':'smp','sv-p':'svp','m-p':'mp','xy-p':'xyp'}
miss=C.defaultdict(lambda:C.defaultdict(list)); noset=C.defaultdict(C.Counter); tot=C.Counter()
for base in ('data','data-asia'):
    for sf in glob.glob(D+base+'/*/*.ts'):
        t=open(sf,encoding='utf8').read(); m=re.search(r'\bid:\s*["\']([^"\']+)',t); d=sf[:-3]
        if not m or not os.path.isdir(d): continue
        sid=m[1]; sn=names(t); ser=sf.split('/')[-2]
        for f in os.listdir(d):
            if not f.endswith('.ts'): continue
            c=open(d+'/'+f,encoding='utf8').read(); n=names(c); no=f[:-3]
            for a,l in L.items():
                if a not in n: continue
                if base=='data' and l not in('de','en') or base=='data-asia' and l in('de','en'): continue
                if a not in sn: continue   # Set nie in dieser Sprache erschienen
                tot[l]+=1; h=have[l].get(ali.get(sid.lower(),sid.lower())) if l in('ja','ko','tw','zh') else have[l].get(sid.lower())
                if h is None: noset[l][ser+' / '+sid+' '+sn.get(a,'')]+=1
                elif nn(no) not in h: miss[l][sid].append((no,n[a],d+'/'+f))
for l in K:
    print('==',l,'geprüft',tot[l],'| fehlende Karten',sum(map(len,miss[l].values())),'| Sets nicht zugeordnet',len(noset[l]),sum(noset[l].values()))
    for s,v in sorted(miss[l].items(),key=lambda x:-len(x[1]))[:16]: print('  ',s,len(v),' '.join(x[0]+'='+x[1] for x in v[:6])[:150])
    print('   ohne Set:',[f'{a}:{b}' for a,b in noset[l].most_common(14)])
json.dump({l:dict(v) for l,v in miss.items()},open('/tmp/claude-0/s/866578010529/scratchpad/gap/miss.json','w'),ensure_ascii=False)
