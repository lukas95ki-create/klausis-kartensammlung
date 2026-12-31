import json,re,os,glob,collections as C
B='/tmp/claude-0/s/866578010529/scratchpad/'; D=B+'rar/t/cards-database-master/'
def low(x): return re.sub(r'[\W_]+','',x.lower().replace('é','e').replace('δ','delta').replace('☆','star').replace('★','star').replace('♀','f').replace('♂','m'))
def names(t):
    m=re.search(r'\n\s*name:\s*\{(.*?)\n?\s*\},?\s*\n',t,re.S); return dict((a.strip('"\''),b) for a,_,b in re.findall(r'(["\']?[\w-]+["\']?)\s*:\s*(["\'`])(.*?)\2(?=\s*[,}\n]|$)',m[1])) if m else {}
SUF=[('VMAX','vmax'),('VSTAR','vstar'),('V-UNION','vunion'),('BREAK','break'),('GX','gx'),('EX','ex'),('ex','ex'),('V','v'),('LV.X','lvx')]
def build():
    de=C.defaultdict(C.Counter); ja=C.defaultdict(C.Counter); sp={}
    F=[(b,f) for b in ('data','data-asia') for f in glob.glob(D+b+'/*/*/*.ts') if 'Pocket' not in f]
    T=[(b,open(f,encoding='utf8').read()) for b,f in F]
    for b,t in T:
        if b!='data': continue
        n=names(t); x=re.search(r'dexId:\s*\[\s*(\d+)\s*\]',t)
        if 'en' in n:
            for l in ('de','fr'): 
                if l in n: de[low(n[l])][n['en']]+=1
            if x and re.fullmatch(r"[A-Z][\w'. :é♀♂-]*",n['en']) and not re.search(r"\b(V|VMAX|VSTAR|ex|EX|GX|BREAK|LV|Dark|Light|Shining|Radiant|Mega|M|Alolan|Galarian|Hisuian|Paldean|Team|G|FB|GL|C|4)\b|'s ",n['en']): sp.setdefault(x[1],C.Counter())[n['en']]+=1
    sp={k:v.most_common(1)[0][0] for k,v in sp.items()}
    for b,t in T:
        if b=='data': continue
        n=names(t).get('ja'); x=re.search(r'dexId:\s*\[\s*(\d+)\s*\]',t)
        if n and x and x[1] in sp:
            e=sp[x[1]]
            for p,q in (('アローラ','Alolan '),('ガラル','Galarian '),('ヒスイ','Hisuian '),('パルデア','Paldean '),('かがやく','Radiant '),('わるい','Dark '),('ひかる','Shining '),('やさしい','Light ')):
                if n.startswith(p): e=q+e
            if re.match('メガ.*ex$',n): e='Mega '+e
            elif re.match('^M.*EX$',n): e='M'+e
            for a,z in SUF:
                if n.endswith(a): e+=' '+a; break
            ja[low(n)][e]+=1
    return {k:v.most_common(1)[0][0] for k,v in de.items()},{k:v.most_common(1)[0][0] for k,v in ja.items()},sp
def cm(n):
    n=re.sub(r'\s*\[[^\]]*\|[^\]]*\]$','',n); n=re.sub(r'\s*\[(?!GL\]|G\]|FB\]|C\]|4\]|E4\])[^\]]*\]?$','',n); n=re.sub(r'\bLv\.\s?\d+','',n); return low(n)
if __name__=='__main__':
    de,ja,sp=build(); json.dump([de,ja,sp],open('nam.json','w'),ensure_ascii=False); print(len(de),len(ja),len(sp),list(ja.items())[:5])
