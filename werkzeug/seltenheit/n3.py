# Katalog um fehlende Sets erweitern (Quellen: TCGdex, pokemon-tcg-data, Bulbapedia, Bilder zusätzlich Limitless)
import json,re,os,glob,sys,subprocess,unicodedata,collections as C,urllib.request as u,urllib.parse as up
from concurrent.futures import ThreadPoolExecutor as TP
R='/home/user/klausis-kartensammlung/'
P,W,A,_=json.load(open('r.json'))
K=json.loads(subprocess.check_output(['node','-e',"globalThis.window=globalThis;const fs=require('fs');for(const l of ['de','en','ja'])(0,eval)(fs.readFileSync('alt/'+l+'.js','utf8'));process.stdout.write(JSON.stringify(KATALOG))"]))
have={l:{s['id'].lower() for s in K[l]} for l in K}
exec("def pid"+open('r1.py').read().split("def pid")[1].split("for l in K:")[0]); _pid=pid
def pid(s): return {'lc':['base6'],'2011bw':['mcd11'],'2012bw':['mcd12'],'2014xy':['mcd14'],'2015xy':['mcd15'],'dv1':['dv1'],'rc':['bw11'],'exu':['ex10'],'fut2020':['fut20'],'sp':['si1x']}.get(s) or _pid(s)
api=lambda l,i:json.load(open(f'api/{l}_{i}.json'))
st=lambda x:re.sub(r'^([A-Za-z]*)0+(?=\d)',r'\1',str(x))
ERA=lambda i:next((e for r,e in [(r'xy|tk-xy|2014xy|2015xy|dc1','XY'),(r'bw|dv1|rc|tk-bw|2011|2012','Schwarz & Weiß'),(r'hgss|col1|tk-hs|L\d|LL','HeartGold & SoulSilver'),(r'pl\d|ru1|Pt','Platin'),(r'dp|tk-dp|DP','Diamant & Perl'),(r'ex|np|tk-ex|ADV|PCG','EX-Reihe'),(r'ecard|bog|sp$|E\d|VS|web','E-Karten (2001–2003)'),(r'lc|miscp|wp','Klassik (1996–2002)'),(r'pop|fut|jumbo','Promos & Boxen')] if re.match(r,i)),None)
def head(x):
    for _ in range(2):
        try: return u.urlopen(u.Request(x,method='HEAD',headers={'User-Agent':'Mozilla/5.0'}),timeout=20).status==200
        except u.HTTPError as e:
            if e.code in(403,404): return False
        except Exception: pass
    return False
def heads(L):
    f='heads.json'; D=json.load(open(f)) if os.path.exists(f) else {}
    L=[x for x in dict.fromkeys(L) if x not in D]
    with TP(40) as t: D.update(zip(L,t.map(head,L)))
    json.dump(D,open(f,'w')); return D
new={'de':[],'en':[],'ja':[]}
# --- Englisch
need=[];E=[]
for f in sorted(glob.glob('api/en_*.json')):
    d=json.load(open(f)); i=d['id']
    if i.lower() in have['en'] or d['serie']['id']=='tcgp' or i in('jumbo','rc') or not d['cards'] : continue
    E.append(d)
    for c in d['cards']:
        if 'image' not in c:
            for p in pid(i):
                n=next((x for x in P[p] if st(x)==st(c['localId'])),None)
                if n: c['p']=f'i{p}/{n}'; need.append('https://images.pokemontcg.io/'+c['p'][1:]+'.png')
H=heads(need)
for d in E:
    i=d['id']; cs=[]
    for c in d['cards']:
        img='t'+c['image'].split('.net/')[1] if 'image' in c else c['p'] if c.get('p') and H['https://images.pokemontcg.io/'+c['p'][1:]+'.png'] else ''
        cs.append([c['localId'],c['name'].strip(),img])
    if not ERA(i): print('??',i)
    new['en'].append(dict(id=i,n=d['name'],o='',d=d.get('releaseDate',''),s=ERA(i),t=d['cardCount']['official'],c=cs))
EN={}
for s in K['en']+new['en']:
    for c in s['c']: EN[s['id'],st(c[0])]=c
# --- Namen Englisch -> Deutsch
N2=C.defaultdict(C.Counter); DE={}
for s in K['de']:
    for c in s['c']:
        e=EN.get((s['id'],st(c[0])))
        if e: N2[e[1]][c[1]]+=1; DE[s['id'],st(c[0])]=c[1]
D=[]
for f in glob.glob('api/de_*.json'):
    d=json.load(open(f))
    if d['id'].lower() in have['de'] or d['serie']['id']=='tcgp': continue
    D.append(d)
    for c in d['cards']:
        e=EN.get((d['id'],st(c['localId'])))
        if e: N2[e[1]][c['name'].strip()]+=1; DE[d['id'],st(c['localId'])]=c['name'].strip()
for q,c in list(N2.items()):
    k=q.lower().replace('-',' '); N2.setdefault('~'+k,C.Counter()).update(c)
SP={a:N2[a].most_common(1)[0][0] for a in list(N2) if re.fullmatch(r"[A-Z][\w.'’♀♂-]+",a)}
def de(n):
    for q in(n,'~'+n.lower().replace('-',' ')):
        if N2.get(q): return N2[q].most_common(1)[0][0]
    return re.sub(r"(?<![\w'’])([A-Z][\w♀♂.-]*?)(?=$|-EX|-GX| |\[)",lambda m:SP.get(m[1],m[1]),n) if not re.search(r"['’]s ",n) else n
# --- Deutsch
pop=[s for s in new['en'] if re.fullmatch(r'pop\d',s['id'])]
for d in D:
    e={st(c[0]):c for s in new['en'] if s['id']==d['id'] for c in s['c']}; own={st(c['localId']):c for c in d['cards']}
    if not d['cards'] and not e: continue
    cs=[]
    for k in (own or e):
        o=own.get(k); x=e.get(k); num=(o or {}).get('localId') or x[0]; nm=o['name'].strip() if o else de(x[1])
        img='t'+o['image'].split('.net/')[1] if o and 'image' in o else ''; en=x[1] if x and x[1]!=nm else ''
        cs.append([num,nm,img,en] if img else [num,nm,x[2] if x else '',en,'en' if x and x[2] else ''])
    es=next((s for s in new['en'] if s['id']==d['id']),None)
    new['de'].append(dict(id=d['id'],n=d['name'],o=es['n'] if es and es['n']!=d['name'] else '',d=d.get('releaseDate',''),s=ERA(d['id']),t=d['cardCount']['official'],c=cs))
for s in pop: new['de'].append({**s,'n':s['n'].replace('Series','Serie'),'o':s['n'],'c':[[c[0],de(c[1]),c[2],c[1] if de(c[1])!=c[1] else '','en' if c[2] else ''] for c in s['c']]})
# --- Japan
J,M=json.load(open('j1.json')); norm=lambda x:re.sub(r'[\W_]','',x).lower()
SETS={norm(s['n']):s['id'] for s in K['en']+new['en']}
SETS|={norm(a):b for a,b in {'Expedition':'ecard1','HeartGold & SoulSilver':'hgss1','BW Promo':'bwp','XY Promo':'xyp','DP Promo':'dpp','HGSS Promo':'hgssp','Nintendo Promo':'np','SM Promo':'smp','SWSH Promo':'swshp','SVP Promo':'svp','Wizards Promo':'basep','Best of Game':'bog','Base Set':'base1','Jungle':'base2','Fossil':'base3','Team Rocket':'base5','XY':'xy1','Black & White':'bw1','151':'sv03.5'}.items()}
def en(t):
    m=re.match(r'^(.*) \((.+) (\S+)\)$',M.get(t,t))
    if not m: return None
    s=m[2]; i=SETS.get(norm(s)) or SETS.get(norm(re.sub('^EX ','',s)))
    if i=='bw11' and m[3].startswith('RC'): i='bw11'
    k=(i,st(m[3])); c=EN.get(k)
    if not i: miss[s]+=1
    return (k,c) if c else None
miss=C.Counter()
LIM=dict(BW1a='BW1b',BW1b='BW1w',BW2='BW2',BW3a='BW3p',BW3b='BW3h',BW4='BW4',BW5a='BW5z',BW5b='BW5n',BW6a='BW6f',BW6b='BW6c',BW7='BW7',BW8a='BW8n',BW8b='BW8f',BW9='BW9',XY1a='XY1x',XY1b='XY1y',XY2='XY2',XY3='XY3',XY4='XY4',XY5a='XY5g',XY5b='XY5t',XY6='XY6',XY7='XY7',XY8a='XY8b',XY8b='XY8r',XY9='XY9',DS='DS',SC='SC',EBB='EBB',CP1='CP1',CP2='CP2')
LIM['BW-P']='BWP'
ID={'Diamond Collection':'DP1a','Pearl Collection':'DP1b','Secret of the Lakes':'DP2','Shining Darkness':'DP3','Moonlit Pursuit':'DP4a','Dawn Dash':'DP4b','Cry from the Mysterious':'DP5a','Temple of Anger':'DP5b','Intense Fight in the Destroyed Sky':'DP6',"Galactic's Conquest":'Pt1','Bonds to the End of Time':'Pt2','Beat of the Frontier':'Pt3','Advent of Arceus':'Pt4','Magma VS Aqua: Two Ambitions':'ADV4','Lost Link':'LL',"Team Rocket's Ambition":'TRA','Unnumbered Promos':'UNN'}
SKIP={'Expansion Pack','Aura Seeker','Mythical & Legendary Dream Shine Collection','Expansion Pack 20th Anniversary','THE BEST OF XY','25th Anniversary Collection','Fever-Burst Fighter','BREAK Starter Pack'}
PD={'BW-P':'2011-01-01','DP-P':'2006-12-01','DPt-P':'2008-10-01','L-P':'2009-09-01','PCG-P':'2004-04-01','ADV-P':'2003-01-01','P':'2001-07-01','T':'2002-01-01','J':'2001-08-01','PLAY':'2003-06-01','PPP':'2006-12-01','UNN':'1996-10-01','TRA':'2002-01-01'}
PNR=C.Counter(); from n1 import B as BB
lst=[];need=[]
for i,j,e,d,cs in J:
    if e in SKIP: continue
    ref=BB.get((j,e))
    if ref: # Doppel-Sets: die richtige Liste per Name wählen
        from j1 import full
        L=[b for a,b in full(ref[2]['link']+' (TCG)') if [x[1] for x in b]==[x[1] for x in ref[1]]]; cs=L[-1]
    i=ID.get(e) or i; i='JP-'+i if e.endswith(' Promos') and i!='UNN' else i
    seen=C.Counter(); o=[]
    for n,(num,nm,rar,t,note,typ) in enumerate(cs,1):
        nm=re.sub(r'\s+',' ',nm) or re.sub(r' \(.*','',t); 
        if not nm: PNR[e]+=1; continue
        z=num.split('/')[0].strip(); z='' if z=='None' or z in('BW-P','L-P','DP-P') else z
        k=st(z) if z else f'u{n}'; seen[k]+=1; fid=k if seen[k]==1 else f'{k}x{seen[k]}'
        x=en(t); g=de(nm); 
        if x and norm(x[1][1])==norm(nm): g=DE.get(x[0],g)
        lim=LIM.get(i) or LIM.get(i.replace('JP-','')); lu=f'l{lim}/{lim}_{k}_R_JP' if lim and z and seen[k]==1 else ''
        if lu: need.append('https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpc/'+lu[1:]+'_SM.png')
        o.append((z.lstrip() and k or '–',g,lu,nm,x and x[1][2],note if e.endswith('Promos') and seen[k]>1 else '',fid,rar))
    m=re.search(r'/(\d+)$',next((c[0] for c in cs if c[0]!='None'),'')); 
    lst.append((i,e,j if ref else '',d or PD.get(i.replace('JP-',''),''),int(m[1]) if m else 0,o))
H=heads(need); RAR={}
for i,e,j,d,t,o in lst:
    cs=[]
    for z,g,lu,nm,ei,note,fid,rar in o:
        ok=lu and H['https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpc/'+lu[1:]+'_SM.png']
        c=[z,g,lu if ok else ei or '',nm if nm!=g else '','' if ok or not ei else 'en',note[:60],ei if ok and ei else '',fid if fid!=z else '']
        while len(c)>3 and not c[-1]: c.pop()
        cs.append(c)
        if rar and rar!='None': RAR.setdefault(i,{})[fid]=rar
    era='Promos & Boxen' if e.endswith('Promos') else ERA(i) or ('E-Karten (2001–2003)' if i=='TRA' else 'Schwarz & Weiß' if re.match('BW|DS|SC|EBB',i) else 'XY')
    if e.endswith('Promos'): e={'UNN':'Promos ohne Nummer'}.get(i,'Promokarten '+i.replace('JP-',''))
    new['ja'].append(dict(id=i,n=e,o=j,d=d,s=era,t=t,c=cs))
# Karten, die nur in Boxen/Decks vorkamen und in keiner Setliste stehen
X=[('Yamabuki City Gym (Deck)','–',"Sabrina's Gengar",'gym2','29'),('7 Illustrators','7','Gengar',None,None),('M Master Deck Build Box','10','Gengar-EX','xy4','34'),('M Master Deck Build Box','11','M Gengar-EX','xy4','35'),('Arceus LV.X Deck','6','Gengar','pl4','17')]
new['ja'].append(dict(id='JP-GENGAR',n='Gengar aus Decks & Boxen',o='',d='',s='Promos & Boxen',t=0,c=[[z,de(n),EN[s,k][2] if s else '',n if de(n)!=n else '','en' if s else '',w,'',f'g{q}'] for q,(w,z,n,s,k) in enumerate(X,1)]))
DK=json.load(open('decks.json')) if os.path.exists('decks.json') else {}
for i,m,e in [('BKB',18,'Schwarz & Weiß'),('BKR',18,'Schwarz & Weiß'),('BKW',18,'Schwarz & Weiß'),('BKZ',18,'Schwarz & Weiß'),('HXY',39,'XY'),('KK',18,'XY'),('XYA',21,'XY'),('XYB',18,'XY')]:
    new['ja'].append(dict(id=i,n='Deck '+i,o='',d='',s=e,t=m,c=[[str(k),DE.get(tuple(DK[f'{i}|{k}'][0]),DK[f'{i}|{k}'][1]) if f'{i}|{k}' in DK else '',f'l{i}/{i}_{k}_R_JP',DK[f'{i}|{k}'][1] if f'{i}|{k}' in DK else ''] for k in range(1,m+1)]))
have3={s['id'].lower() for s in K['ja']}
new['ja']=[s for s in new['ja'] if s['id'].lower() not in have3 or print('DOPPELT',s['id'])]
json.dump(RAR,open('jrar.json','w'))
for l in new:
    al=K[l]+new[l]; er=list(dict.fromkeys(s['s'] for s in al)); T={s['s'] for s in new[l]}; out=[]
    for e in er:
        g=[s for s in al if s['s']==e]
        if e in T: g.sort(key=lambda s:s['d'],reverse=True)
        out+=g
    assert len({s['id'] for s in out})==len(out)
    for s in out:
        q=[c[7] if len(c)>7 and c[7] else c[0] for c in s['c']]
        if len(q)!=len(set(q)): print('Nummer doppelt',l,s['id'],[x for x,n in C.Counter(q).items() if n>1][:9])
    open(R+f'katalog/{l}.js','w',encoding='utf8').write(f'window.KATALOG=window.KATALOG||{{}};KATALOG.{l}=[\n'+',\n'.join(json.dumps(s,ensure_ascii=False,separators=(',',':'),sort_keys=True) for s in out)+'\n];\n')
    n=[c for s in new[l] for c in s['c']]; print(l,'+',len(new[l]),'Sets',len(n),'Karten; ohne Bild',sum(not c[2] for c in n),'Ersatzbild',sum(len(c)>4 and c[4]=='en' for c in n),'| gesamt',sum(len(s['c']) for s in out))
    print('  ohne Bild:',[(s['id'],x,len(s['c'])) for s in new[l] if (x:=sum(not c[2] for c in s['c']))])
print('ohne Namen',PNR,'| Sets ohne Zuordnung',miss.most_common(25))
for i in('DP1a','XY4','VS1','E5','UNN','JP-BW-P'): print(i,[s['c'][:4] for s in new['ja'] if s['id']==i])
