import sys,json,re,collections as C
sys.path.insert(0,'/home/user/klausis-kartensammlung/werkzeug/cardmarket'); from kat import *
B='/tmp/claude-0/s/866578010529/scratchpad/'
P={p['idProduct']:p for p in json.load(open(B+'cm/products_singles_6.json'))['products']}; rows,ids=json.load(open(B+'cm/map1.json')); de_en,ja_en,_=json.load(open(B+'cm/nam.json'))
KO,E,JJ=json.load(open(B+'gap/ers.json')); I=json.load(open(B+'gap/img.json')); M=json.load(open(B+'gap/miss.json')); info={x['id']:x for x in JJ}
K={l:katalog(l) for l in LANGS}; S={l:selten(l) for l in LANGS}
# Cardmarket-Nummer je Karte und Motivgruppe (idMetacard)
pid=C.defaultdict(list); W=C.defaultdict(list)
for i,l in ids.items():
    for s,n,w in l:
        if not w: pid[(s,nn(n))].append(int(i))
        else: W[(s,nn(n))].append(int(i))
enr={(s,n):r for s,x in S['en'].items() for r,v in x.items() for n in v.split(',')}
meta=C.defaultdict(list)
for s in K['en']:
    for c in s['c']:
        if not c[2]: continue
        for i in W.get((s['id'],nn(c[0])),[]): 
            if i in P: meta[P[i]['idMetacard']].append((s['id'],c,enr.get((s['id'],fest(c)),'')))
en_de=C.defaultdict(C.Counter)
Den={(s['id'],nn(c[0])):c for s in K['en'] for c in s['c']}
for s in K['de']:
    for c in s['c']:
        e=Den.get((s['id'],nn(c[0])))
        if e: en_de[low(e[1])][c[1]]+=1
en_de={k:v.most_common(1)[0][0] for k,v in en_de.items()}
name={}
for s in K['ja']:
    for c in s['c']:
        if len(c)>3 and c[3]: name.setdefault(low(c[3]),C.Counter())[c[1]]+=1
cmn=lambda n: re.sub(r'\s*\[.*','',n).strip()
neu=C.Counter(); bild=C.Counter(); prob=[]
for l in ('ja','ko'):
    by={s['id']:s for s in K[l]}
    for s,L in M[l].items():
        st=by[s]; have={nn(c[0]) for c in st['c']}
        for n,t,_ in L:
            if not re.fullmatch(r'\d+',n) or s=='VS1' or nn(n) in have: continue
            x=info.get(f'{s}|{n}',{}); p=[P[i] for i in pid.get((s,nn(n)),[]) if i in P] if l=='ja' else []
            en=cmn(p[0]['name']) if p else ja_en.get(low(t),'')
            nm=name[low(t)].most_common(1)[0][0] if low(t) in name else en_de.get(low(en)) or en or t
            basis='基本' in t
            if basis: nm={'草':'Pflanzen','炎':'Feuer','水':'Wasser','雷':'Elektro','超':'Psycho','闘':'Kampf','悪':'Finsternis','鋼':'Metall','フ':'Feen','ド':'Drachen'}.get(t[2],'')+'-Energie'
            nm={'スクランブルスイッチ':en_de.get('scrambleswitch','Scramble Switch'),'기본 강철 에너지':'Metall-Energie','기본 악 에너지':'Finsternis-Energie'}.get(t,nm)
            sup=x.get('tt')=='Supporter' or x.get('cat')=='Pokemon'
            r='' if s=='M6a' else 'HR' if (x.get('rar') or '').lower()=='hyper rare' or x.get('tt')=='Supporter' else 'UR' if x.get('rar')=='Secret Rare' else ''
            if s=='M6a': r='CC' if int(n)>135 else ''
            if t=='スクランブルスイッチ': r='ACE'
            im=I.get(f'{s}|{n}'); k=KO.get(f'{s}|{n}'); tag=''; q='eigen'
            if not im and k: im=k; tag='ko'; q='koreanisch'
            if not im and p:
                c=sorted([(int(re.sub(r'\D','',str(c[0])) or 0),sid,c,rr) for sid,c,rr in meta[p[0]['idMetacard']] if rr in('HR','UR')],key=lambda y:(y[1],y[0]))
                a=[y for y in c if y[3]==r]
                if a: im=a[0][2][2]; tag='en'; q='englisch gleich'
            if not im and p:
                c=sorted([(rr not in('SR','HR','UR','RR'),sid,str(c[0]),c) for sid,c,rr in meta[p[0]['idMetacard']]],key=lambda y:y[:3])
                if c: im=c[0][3][2]; tag='bsp'; q='beispiel'
            if not im: q='ohne'
            bild[q]+=1; neu[s]+=1
            if not p: prob.append((l,s,n,t,nm))
            c=[str(int(n)),nm,im or '',t]
            if tag: c+= [tag]
            st['c'].append(c)
            if r:
                z=S[l].setdefault(s,{}); z[r]=(z[r]+',' if z.get(r) else '')+str(int(n))
        st['c'].sort(key=lambda c:(0,int(c[0])) if str(c[0]).isdigit() else (1,0))

num=lambda c:(0,int(c[0])) if str(c[0]).isdigit() else (1,0)
# Promos nach der Liste bei Bulbapedia. Beispielbild nur bei Trainer- und Energiekarten, Pokémon-Promos haben eigene Motive
jimg={}
for i,l in ids.items():
    if int(i) in P:
        for s,n,w in l:
            if not w: jimg.setdefault(low(cmn(P[int(i)]['name'])),[]).append((s,nn(n)))
jc={(s['id'],nn(c[0])):c for s in K['ja'] for c in s['c']}
E8=['Grass','Fire','Water','Lightning','Psychic','Fighting','Darkness','Metal']; ED=dict(zip(E8,['Pflanzen','Feuer','Wasser','Elektro','Psycho','Kampf','Finsternis','Metall']))
PR={'SP':[(60+i,e+' Energy','Champions-League-Stempel 2020') for i,e in enumerate(E8)]+[(165,'Leon',''),(277,'Ultra Ball',''),(303,'Barry',''),(304,'Lucario V','*'),(305,'Lucario VSTAR','*'),(306,'Celebratory Fanfare',''),(307,'Hisuian Voltorb','*'),(308,'Hisuian Typhlosion V','*'),(309,'Energy Loto',''),(323,'Pikachu','*')]+[(329+i,e+' Energy','Champions-League-Stempel 2023') for i,e in enumerate(E8)],
 'SVP':[(147,"Morty's Conviction",''),(154,'Nemona','')],'SMP':[(400,'Pikachu','*'),(401,'Friends in Alola','')],
 'MP':[(52,'Poké Pad',''),(77,'Jumbo Ice Cream',''),(78,'Ultra Ball',''),(79,'Rare Candy',''),(80,'Pokégear 3.0',''),(81,'Air Balloon',''),(82,'Waitress',''),(83,"Brock's Scouting",''),(84,"Boss's Orders",'')]}
pn=0
for sid,L in PR.items():
    st=next(x for x in K['ja'] if x['id']==sid); have={nn(c[0]) for c in st['c']}
    for n,en,v in L:
        if str(n) in have: print('schon da',sid,n); continue
        e=en.split(' ')[0]; o=''; im=''
        q=[jc[k] for k in jimg.get(low(en),[]) if k in jc and jc[k][2] and len(jc[k])>3 and (len(jc[k])<5 or not jc[k][4])]
        if not q and en.endswith(' Energy') and e in ED: q=[c for x in K['ja'] if x['id']=='SVI' or x['id'][:2] in('S1','SA','SH') for c in x['c'] if len(c)>3 and low(c[1])==low(ED[e]+'-Energie') or c[1]==ED[e]+'-Energie'][:1]
        nm=ED[e]+'-Energie' if e in ED and en.endswith('Energy') else (q[0][1] if q else en_de.get(low(en),en)); o=q[0][3] if q and len(q[0])>3 else ''
        if q and v!='*': im=q[0][2]
        st['c'].append([str(n),nm,im,o,'bsp' if im else '','' if v=='*' else v]); S['ja'].setdefault(sid,{}); pn+=1; print(sid,st['c'][-1])
    st['c'].sort(key=num)
# Koreanisch und Taiwan: gleiche Sets, gleiche Nummern. Was dort fehlt, kommt aus dem japanischen Set, das Bild ist entsprechend beschriftet
JS={s['id']:s for s in K['ja']}; jr={(s,n):r for s,x in S['ja'].items() for r,v in x.items() for n in v.split(',')}; an=C.Counter()
twn={}
for x in K['tw']:
    for c in x['c']:
        a=jc.get((x['id'],nn(c[0])))
        if a and len(a)>3 and a[3] and len(c)>3 and c[3]: twn.setdefault(low(a[3]),C.Counter())[c[3]]+=1
for l in ('ko','tw'):
    for st in K[l]:
        a=JS.get(st['id']); 
        if not a or st['id'] in('SI','SP5','MC','SP','SVP','SMP','MP') or re.search('P$',st['id']): continue
        have={nn(c[0]) for c in st['c']}
        for c in a['c']:
            if not str(c[0]).isdigit() or nn(c[0]) in have: continue
            k=KO.get(f"{st['id']}|{int(c[0]):03d}") if l=='ko' else None
            tag=c[4] if len(c)>4 and c[4] else ('ja' if c[2] else ''); 
            x=[str(int(c[0])),c[1],k or c[2],(twn[low(c[3])].most_common(1)[0][0] if l=='tw' and len(c)>3 and low(c[3]) in twn else '')]+([] if k or not tag else [tag]); 
            st['c'].append(x); an[l]+=1; r=jr.get((st['id'],fest(c)))
            if r: z=S[l].setdefault(st['id'],{}); z[r]=(z[r]+',' if z.get(r) else '')+x[0]
        st['c'].sort(key=num)
print('Promos',pn,'KO/TW',an)
print(sum(neu.values()),bild,'ohne Cardmarket',len(prob),prob[:12]); print([c for s in K['ja'] if s['id']=='S6H' for c in s['c']][-13:]); print([c for s in K['ja'] if s['id']=='SM12a' for c in s['c']][-20:]); print([c for s in K['ja'] if s['id']=='M6a' for c in s['c'] if str(c[0]).isdigit()][-6:])
if '-w' in sys.argv:
    for l in ('ja','ko','tw'): schreib(l,K[l],S[l])
