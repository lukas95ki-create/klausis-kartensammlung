import json,re,sys,collections as C
sys.path[:0]=['.','/home/user/klausis-kartensammlung/werkzeug/cardmarket']; import tab; from t3 import W,P,L,cm; from kat import *
B=json.load(open('bau1.json')); RD=json.load(open('redir.json')); SM=json.load(open('setmap.json')); SM['Expedition']='ecard1'
LN=[l for l in LANGS if l!='xx']+['xx']; LANGS=LN; K={l:[{**s,'c':[c for c in s['c'] if not (len(c)>7 and str(c[7]).startswith('cm'))]} for s in katalog(l) if not re.match(r'cm\d',s['id'])] if os.path.exists(R+f'katalog/{l}.js') else [] for l in LN}; S={l:{k:v for k,v in (selten(l) if os.path.exists(R+f'selten/{l}.js') else {}).items() if not re.match(r'cm\d',k)} for l in LN}
ZU=json.load(open('zuordnung.json')); PI={p['idProduct']:p for l in P.values() for p in l}
al={}; ids=C.defaultdict(list)
for l_ in ('en','ja'):
    for s_ in K[l_]:
        F_=ZU[l_].get(s_['id'],{})
        for c_ in s_['c']:
            if fest(c_) in F_: ids[str(F_[fest(c_)])].append((s_['id'],str(c_[0]).split('/')[0],l_=='en'))
rar={l:{(s,n):r for s,x in S[l].items() for r,v in x.items() for n in v.split(',')} for l in ('en','ja')}
idx={l:{(s['id'],nn(str(c[0]).split('/')[0])):(s,c) for s in K[l] for c in s['c']} for l in ('en','ja','de')}
en_de=C.defaultdict(C.Counter)
for (s,n),(st,c) in idx['en'].items():
    d=idx['de'].get((s,n)); 
    if d: en_de[low(c[1])][d[1][1]]+=1
en_de={k:v.most_common(1)[0][0] for k,v in en_de.items()}
meta=C.defaultdict(list)
for i,l in ids.items():
    if int(i) not in PI: continue
    for s,n,w in l:
        lg='en' if w else 'ja'; x=idx[lg].get((s if w else al.get(s,s),nn(n)))
        if x and x[1][2]: meta[PI[int(i)]['idMetacard']].append((lg,x[0],x[1],rar[lg].get((x[0]['id'],fest(x[1])),'')))
RC={'Common':'C','Uncommon':'U','Rare':'R','RareHolo':'H','Rare Holo':'H','Double Rare':'RR','Ultra-Rare Rare':'RR','Rare VMAX':'RRR','Rare VSTAR':'RRR','ACE SPEC Rare':'ACE','Rare Radiant':'K','Rare Holo VMAX':'RRR','S':'S','SSR':'SSR','CHR':'CHR','Shining':'SH','A':'A','PR':'PS','TR':'R','AR':'AR','SAR':'SAR','SR':'SR','HR':'HR','UR':'UR','RR':'RR','RRR':'RRR','C':'C','U':'U','R':'R','MUR':'MUR','MA':'MA','K':'K','ACE':'ACE','CSR':'CSR','Common Holo':'C','Uncommon Holo':'U'}
HOCH={'SR','HR','UR','SAR','AR','CHR','CSR','SSR','S','MUR','FUT','BWR'}
MO={m:i+1 for i,m in enumerate('January February March April May June July August September October November December'.split())}
def datum(p):
    t=(p or '').split('|')[0].split('#')[0]; w=W.get(t,'')
    m=re.search(r'\|\s*(?:release\w*|period)\s*=\s*(.*)',w) or re.search(r'released?\b(.{0,160})',w); r=[]
    for a in ([m[1]] if m else [])+[w[:6000]]:
        x=re.search(r'(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2})(?:st|nd|rd|th)?,? (\d{4})',a)
        if x: return f'{x[3]}-{MO[x[1]]:02d}-{int(x[2]):02d}'
        x=re.search(r'(January|February|March|April|May|June|July|August|September|October|November|December) (\d{4})',a)
        if x: return f'{x[2]}-{MO[x[1]]:02d}-01'
    return ''
ER=[('2001-12-01','Klassik (1996–2002)'),('2003-01-31','E-Karten (2001–2003)'),('2006-11-29','EX-Reihe'),('2008-10-12','Diamant & Perl'),('2009-10-08','Platin'),('2010-12-14','HeartGold & SoulSilver'),('2013-11-07','Schwarz & Weiß'),('2016-12-08','XY'),('2019-12-05','Sonne & Mond'),('2023-01-19','Schwert & Schild'),('2025-07-31','Karmesin & Purpur'),('9999','Mega-Entwicklung')]
def era(l,name,d,p):
    w=W.get((p or '').split('#')[0].split('|')[0],'')[:9000]
    if l in('zh','xx','tw'):
        for a,b in (('GX',"Sonne & Mond"),(r'V Starter|VSTAR|VMAX|Clash|Primordial|Gallant|Dynamax|Sword','Schwert & Schild')):
            if re.search(a,name): return b
        if name in('Tag Team Collection','Sky Ruler','Hidden Shadow','First Impact','Legends Awakened','Legendary Clash','Golden Energy','Battle Party Set',"Meowth's Slick Trick") : return 'Sonne & Mond' if name!="Meowth's Slick Trick" else 'Schwert & Schild'
        if name in('Shadowy Threats','Blue Blaze','Mega Evolution','Void Blast'): return 'Mega-Entwicklung'
        if re.search('Gift Box|Gather|Trainer Collection',name): return 'Promos & Boxen'
        return 'Karmesin & Purpur'
    return next(e for x,e in ER if d<=x) if d else 'Promos & Boxen'
def tage(a,b):
    f=lambda x:int(x[:4])*365+int(x[5:7] or 1)*30 if x else 0
    return abs(f(a)-f(b)) if a and b else 9999
stat=C.Counter(); aus=[]; nr_=lambda x:int(re.sub(r'\D','',x) or 0)
def zahl(n):
    n=re.sub(r'\s','',n or ''); return n
for e,x in tab.A.items():
    l=x['l']; pr=B[e]
    if not pr: print('leer',e,x['n']); continue
    base=x['s'][1:] if (x['s'] or '')[:1]=='~' else None; bs=next((s for s in K[l] if s['id']==base),None) if base else None
    name=x['n']%bs['n'] if base and '%s' in x['n'] else x['n']
    d=x['d'] if x['d'] is not None else bs['d'] if bs else datum(x['p'])
    if d and len(d)==4: d+='-01-01'
    s=bs['s'] if bs else x['s'] or era(l,x['n'],d,x['p'])
    den=C.Counter(y[3].split('/')[1] for y in pr if y[3] and '/' in y[3]); voll=len(den)>1 and s!='x'
    promo=bool(x['p'] and 'Promotional' in x['p'])
    cards=[]; dup=C.Counter()
    # gleiche Karte im Hauptset: Nummer übernehmen
    bm=C.defaultdict(list)
    if bs:
        for i,q in ids.items():
            if int(i) in PI:
                for a,b,w in q:
                    if al.get(a,a)==base and bool(w)==(l=='en'): bm[PI[int(i)]['idMetacard']].append((nr_(b),b))
    for y in pr:
        pid,nam,mc,num,link,pos,feld=y
        r=''
        for z in (feld or []):
            if z.strip('}') in RC: r=RC[z.strip('}')]
        n=zahl(num); 
        if promo and '/' in n: n=n.split('/')[0]
        if not voll and '/' in n: n=n.split('/')[0]
        if re.fullmatch(r'\d+',n): n=str(int(n))
        ex=None
        if link:
            t=RD.get(link) or link; m=re.match(r'.* \((.*) ([\w!?]+)\)$',t)
            if m and SM.get(m[1]): ex=idx['en'].get((SM[m[1]],nn(m[2])))
        g=meta.get(mc,[])
        if bs and bm.get(mc):
            b=sorted(bm[mc]); n=str(b[0][1]); n=str(int(n)) if n.isdigit() else n; q=idx[l].get((base,nn(b[0][1]))); ex=q or ex
            if not r and q: r=rar[l].get((base,fest(q[1])),'')
        # Bild
        im=None; exakt=l=='en' and link and ex and not RD.get(link,link)!=link and x['p'] and re.search('Prize Pack|Trick or',x['p'])
        c=[h for h in g if h[2][2]]
        if exakt or (bs and ex): im=ex[1][2]
        else:
            if r in HOCH:
                q=[h for h in c if h[3]==r]; q.sort(key=lambda h:(h[0]!='ja',tage(h[1]['d'],d)))
                if q: im=q[0][2][2]
            if not im and ex and ex[1][2]: im=ex[1][2]
            if not im and c:
                w='en' if l=='en' else 'ja'; c.sort(key=lambda h:(h[3] in HOCH,h[0]!=w,tage(h[1]['d'],d))); im=c[0][2][2]
        if exakt and not r: r=rar['en'].get((ex[0]['id'],fest(ex[1])),'')
        a=re.sub(r'\s*\[(?!GL)[^\]]*\]?$','',nam).strip(); a=re.sub(r'\s*\bLv\.\s?\d+','',a)
        if l=='en': nm=a
        else:
            nm=None
            if ex:
                q=idx['de'].get((ex[0]['id'],nn(ex[1][0]))) if any(ex[0] is s2 for s2 in K['en']) else None; nm=q[1][1] if q else None
            nm=nm or en_de.get(low(a)) or a
        nm=nm.rstrip('*')
        stat['mit Bild' if im else 'ohne Bild']+=1; stat['Nummer' if n else 'ohne Nummer']+=1
        dup[(n,low(a))]+=1
        cards.append([pos if pos is not None else 9999,n or '–',nm,im or '','bsp' if im and not exakt else '',(n,low(a)),pid,r])
    lauf=C.Counter(); C2=[]; Z={}
    pp=sorted(C.Counter()) ; preis=None
    cards.sort(key=lambda y:(y[1]=='–',nr_(y[1].split('/')[0]) if bs else y[0],y[6]))
    for pos,n,nm,im,tg,k,pid,r in cards:
        lauf[k]+=1; v=f'V.{lauf[k]}' if dup[k]>1 else ''
        C2.append([n,nm,im,'',tg,v,'',f'cm{pid}'])
        if r: Z.setdefault(r,[]).append(f'cm{pid}')
    o=den.most_common(1)[0][0] if len(den)==1 else ''
    st={'id':'cm'+e,'n':name,'d':d,'s':s,'o':'','t':int(o) if o.isdigit() else 0,'c':C2}
    aus.append((l,st,Z)); 
    if e in('6009','6455'):
        dn=next(s2 for s2 in K['de'] if s2['id']==base); q=json.loads(J(st)); q['n']=x['n']%dn['n']; q['d']=dn['d']; di={nn(c[0]):c for c in dn['c']}
        for c in q['c']:
            z=di.get(nn(c[0])); 
            if z: c[1]=z[1]; c[2]=z[2] or c[2]; c[4]=c[4]
        aus.append(('de',q,Z))
for l,st,Z in aus:
    # hinter die Sets mit gleichem oder späterem Datum einsortieren
    i=next((i for i,s in enumerate(K[l]) if (s['d'] or '')<(st['d'] or '')),len(K[l])); K[l].insert(i,st); S[l][st['id']]={r:','.join(v) for r,v in Z.items()}

# Karten, die bei bekannten japanischen Sets fehlen, und Sonderdrucke
RS=json.load(open('rest.json')); setz={l:{s['id']:s for s in K[l]} for l in K}; dazu=C.Counter(); bund=C.defaultdict(list)
def bild(mc,link,l,d,r):
    ex=None
    if link:
        t=RD.get(link) or link; m=re.match(r'.* \((.*) ([\w!?]+)\)$',t)
        if m and SM.get(m[1]): ex=idx['en'].get((SM[m[1]],nn(m[2])))
    c=[h for h in meta.get(mc,[]) if h[2][2]]; q=sorted([h for h in c if h[3]==r],key=lambda h:(h[0]!='ja',tage(h[1]['d'],d))) if r in HOCH else []
    im=q[0][2][2] if q else ex[1][2] if ex and ex[1][2] else sorted(c,key=lambda h:(h[3] in HOCH,h[0]!=l,tage(h[1]['d'],d)))[0][2][2] if c else ''
    return im,ex
rein=lambda n: re.sub(r'\s*\bLv\.\s?\d+','',re.sub(r'\s*\[(?!GL)[^\]]*\]?$','',n)).strip()
def deutsch(a,ex):
    q=idx['de'].get((ex[0]['id'],nn(ex[1][0]))) if ex and any(ex[0] is s2 for s2 in K['en']) else None
    return (q[1][1] if q else None) or en_de.get(low(a)) or a
skip={'XYP','UNN','SMP','JP-BW-P','JP-PCG-P','SVP','MP'}
for l,s,pid,nam,mc,art,nr,link,feld in RS:
    st=setz[l][s]; a=rein(nam)
    if re.search('code card',nam,re.I): continue
    if l=='ja' and (art=='nummer' or art=='neu' and s not in skip):
        r=''
        for z in (feld or []):
            if z.strip('}') in RC: r=RC[z.strip('}')]
        im,ex=bild(mc,link,l,st['d'],r); n='–'
        if art=='nummer': n=nr.split('/')[0]; n=str(int(n)) if n.isdigit() else n
        if n!='–' and any(nn(c[0])==nn(n) for c in st['c']): n='–'
        c=[n,deutsch(a,ex),im,'','bsp' if im else '','','',f'cm{pid}']
        i=next((i for i,x in enumerate(st['c']) if nr_(str(x[0]))>nr_(n)),len(st['c'])) if n!='–' else len(st['c']); st['c'].insert(i,c)
        if r: x=S[l].setdefault(s,{}); x[r]=','.join([y for y in x.get(r,'').split(',') if y]+[f'cm{pid}'])
        dazu[(l,art)]+=1; dazu[(l,'Bild' if im else 'ohne Bild')]+=1
    elif art=='zweit' or l=='en' and art=='neu':
        im,ex=bild(mc,link,l,st['d'],''); 
        if isinstance(nr,list): nr=nr[0] if len(nr)==1 else ''
        # gleiche Karte im selben Set bevorzugen
        h=[h for h in meta.get(mc,[]) if h[1] is st and h[2][2]]
        if h: im=sorted(h,key=lambda h:(h[3] in HOCH,nr_(str(h[2][0]))))[0][2][2]
        bund[(l,st['s'])].append((st['d'] or '',st['n'],nr_(nr or '9999'),pid,nr or '–',a if l=='en' else deutsch(a,ex),im)); dazu[(l,'Sonderdruck')]+=1; dazu[(l,'Bild' if im else 'ohne Bild')]+=1
# Übersetzte Fantasienamen durch die richtigen Kartennamen ersetzen (deutsch, sonst englisch)
FREMD=re.compile('[぀-ヿ一-鿿가-힯]'); en_n={low(c[1]) for st in K['en'] for c in st['c']}; de_n={low(c[1]) for st in K['de'] for c in st['c']}; um=C.Counter(); bsp_=[]
schlecht=lambda c: bool(FREMD.search(c[1])) or (low(c[1]) not in de_n and low(c[1]) not in en_n)
for st in K['ja']:
    F_=ZU['ja'].get(st['id'],{})
    for c in st['c']:
        if len(c)>7 and str(c[7]).startswith('cm') or not c[1] or not schlecht(c): continue
        p=PI.get(F_.get(fest(c))); 
        if not p: continue
        a=rein(p['name'].replace(' - ',' – ') if 0 else p['name']); pk='[' in re.sub(r'\[[A-Z]+\]','',p['name'])
        if pk and not FREMD.search(c[1]) or '[' in c[1]: continue
        n=deutsch(a,None)
        if low(n) in low(c[1]) and len(c[1])>len(n): continue
        while len(c)<4: c.append('')
        if FREMD.search(c[1]) and not c[3]: c[3]=c[1]
        if n!=c[1]:
            if len(bsp_)<4000: bsp_.append((st['id'],c[0],c[1],n))
            c[1]=n; um['ja']+=1
jn={(st['id'],nn(str(c[0]).split('/')[0])):c for st in K['ja'] for c in st['c']}
WB=C.defaultdict(C.Counter)
for x in bsp_: WB[low(x[2])][x[3]]+=1
def setze(l,st,c,n):
    while len(c)<4: c.append('')
    if FREMD.search(c[1]) and not c[3]: c[3]=c[1]
    bsp_.append((l,st['id'],c[0],c[1],n)); c[1]=n; um[l]+=1
for st in K['ko']:
    for c in st['c']:
        w=WB.get(low(c[1])) if c[1] and schlecht(c) else None
        if w and len(w)==1: setze('ko',st,c,next(iter(w)))
TW=C.defaultdict(C.Counter); offen_=[]
for st in K['tw']:
    k=[(c,jn.get((st['id'],nn(str(c[0]).split('/')[0])))) for c in st['c']]; g_=[(c,j) for c,j in k if j and c[1] and j[1] and not schlecht(c) and not schlecht(j)]
    gut=len(g_)>=20 and len(st['c'])>55 and all(low(c[1])==low(j[1]) for c,j in g_)
    for c,j in k:
        if not c[1] or not schlecht(c): continue
        if gut and j and j[1] and not FREMD.search(j[1]):
            if FREMD.search(c[1]): TW[c[1]][j[1]]+=1
            setze('tw',st,c,j[1])
        else: offen_.append((st,c))
for st,c in offen_:
    w=(WB if not FREMD.search(c[1]) else TW).get(low(c[1]) if not FREMD.search(c[1]) else c[1])
    if w and w.most_common(1)[0][1]>=.9*sum(w.values()): setze('tw',st,c,w.most_common(1)[0][0])
print('tw uneinig',[(k,dict(v)) for k,v in TW.items() if len(v)>1][:12])
# Koreanische Trainerkarten stehen im Set in anderer Reihenfolge als in Japan: ohne sichere Nummer keine Nummer
ALT={l:set(v) for l,v in json.load(open('../gap/keys_vorher.json')).items()}
for st in K['ko']:
    F_=ZU['ja'].get(st['id'],{}); nk=[c for c in st['c'] if f"{st['id']}|{fest(c)}" not in ALT['ko']]
    for c in nk:
        j=jn.get((st['id'],nn(str(c[0]).split('/')[0]))); p=PI.get(F_.get(fest(j))) if j else None
        if p and '[' not in re.sub(r'\[[A-Z]+\]','',p['name']) and str(c[0])!='–':
            while len(c)<7: c.append('')
            if len(c)<8: c.append('')
            a=fest(c); c[7]='x'+a; c[0]='–'; um['ko ohne Nummer']+=1
            for r,v in S['ko'].get(st['id'],{}).items(): S['ko'][st['id']][r]=','.join('x'+y if y==a else y for y in v.split(','))
    st['c'].sort(key=lambda c:c[0]=='–') if any(c[0]=='–' for c in nk) else None
print('Namen',um); import random; random.seed(4); print(random.sample(bsp_,40)); print('noch fremd',{l:sum(1 for st in K[l] for c in st['c'] if FREMD.search(c[1])) for l in ('ja','ko','tw')})
kz=lambda x: re.sub(r'\W','',low(x))[:8]
for (l,era_),v in bund.items():
    v.sort(); z=C.Counter((x[1],x[4],x[5]) for x in v); lf=C.Counter(); C2=[]
    for d,sn,_,pid,n,a,im in v:
        k=(sn,n,a); lf[k]+=1; C2.append([n,a,im,'','bsp' if im else '',sn+(f' V.{lf[k]}' if z[k]>1 else ''),'',f'cm{pid}'])
    st={'id':'cm0'+kz(era_),'n':'Sonderdrucke: '+re.sub(r' \(.*','',era_),'d':'','s':era_,'o':'','t':0,'c':C2}; K[l].append(st); S[l][st['id']]={}
print(dict(dazu)); print({k:len(v) for k,v in bund.items()})
print(stat,{l:(len(K[l]),sum(len(s['c']) for s in K[l])) for l in K}); print('ohne Datum',[(s['id'],s['n']) for l,s,_ in aus if not s['d']])
for l,s,Z in aus[::14]: print(l,s['id'],s['n'],s['d'],s['s'],s['t'],s['c'][:2],s['c'][-1])
if '-w' in sys.argv:
    for l in LN: schreib(l,K[l],S[l])
