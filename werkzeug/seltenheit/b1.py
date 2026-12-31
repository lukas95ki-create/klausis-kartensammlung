import json,re,datetime,collections as C
from concurrent.futures import ThreadPoolExecutor as TP
from bulb import page
w=json.load(open('../jp.json'))['parse']['wikitext']['*']; S=[];era=''
for blk in re.split(r'\n\|-',w):
    for h in re.findall(r'\n===+ *([^=\n]+?) *===',blk[:0] or ''): era=h
    m=re.search(r'\|\s*(?:rowspan=\d+ *\| *)?([^|\n]*?)<br */?>\s*\'*\{\{TCG\|([^}|]+)(?:\|([^}]+))?\}\}',blk) 
    d=re.search(r'([A-Z][a-z]+ \d{1,2}, \d{4})',blk)
    if m:
        after=blk[m.end():].strip().split('\n'); en=after[0] if after and after[0].startswith('|') else (after[1] if len(after)>1 else '')
        S.append(dict(era=era,ja=m[1].strip(),link=m[2],n=m[3] or m[2],en=re.sub(r'\{\{TCG\|([^}|]+)[^}]*\}\}',r'\1',en.strip('| ')),d=datetime.datetime.strptime(d[1],'%B %d, %Y').strftime('%Y-%m-%d') if d else ''))
    h=re.findall(r'\n===+ *([^=\n]+?) *===',blk)
    if h: era=h[-1]
print(len(S),C.Counter(s['era'] for s in S))
def nm(x):
    x=re.sub(r'\{\{TCG ID\|[^|}]*\|([^|}]*)\|[^|}]*(?:\|([^|}]*))?\}\}',lambda m:m[2] or m[1],x); x=re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]',r'\1',x); x=re.sub(r'\[\[([^\]]*)\]\]',r'\1',x)
    for a,b in {'{{EX}}':'-EX','{{GX}}':'-GX','{{TT GX}}':'-GX','{{ex}}':' ex','{{Mega ex}}':' ex','{{TCGV}}':' V','{{VMAX}}':' VMAX','{{VSTAR}}':' VSTAR','{{V-UNION}}':' V-UNION','{{Mega}}':'M ','{{BREAK}}':' BREAK','{{LV.X}}':' LV.X','{{Prime}}':'','{{Star}}':' ★','{{Prism Star}}':' ◇','{{delta species}}':' δ','{{Delta}}':' δ','{{LEGEND}}':' LEGEND','{{SP|GL}}':' GL','{{SP|G}}':' G','{{SP|4}}':' 4','{{SP|C}}':' C','{{SP|FB}}':' FB','{{SP|M}}':' M'}.items(): x=x.replace(a,b)
    x=re.sub(r'\{\{TCG\|([^|}]*)(?:\|([^}]*))?\}\}',lambda m:m[2] or m[1],x)
    un.update(re.findall(r'\{\{[^}]*\}\}',x)); return re.sub(r'\{\{[^}]*\}\}|<[^>]*>|\'\'+','',x).strip()
un=C.Counter()
def split(e):
    o=[];b=0;c=''
    for ch in e:
        b+=ch in'{['; b-=ch in'}]'
        if ch=='|' and not b: o.append(c); c=''
        else: c+=ch
    return o+[c]
def lists(t):
    w=page(t); o=[]
    for part in re.split(r'(?=\{\{Setlist/\w*header)',w,flags=re.I)[1:]:
        h=re.search(r'title=([^|}]*(?:\{\{[^}]*\}\}[^|}]*)*)',part); cs=[]
        for e in re.findall(r'\{\{Setlist/\w*entry\|(.*)\}\}',part,flags=re.I):
            f=split(e); 
            if len(f)>=2: cs.append([f[0].strip(),nm(f[1]),f[4].strip() if len(f)>4 else ''])
        o.append((re.sub(r'[{}]|TCG\|','',h[1]) if h else '',cs))
    return o
names=sorted({s['link']+' (TCG)' for s in S})
def go(t):
    try: return t,lists(t)
    except Exception as e: return t,str(e)
if __name__=='__main__':
    with TP(4) as t: D=dict(t.map(go,names))
    for s in S:
        l=D[s['link']+' (TCG)']; s['lists']=l if isinstance(l,list) else []; 
        print(s['era'],'|',s['ja'][:16],'|',s['n'],'|',s['en'][:40],'|',s['d'],'|',[(a[:28],len(b)) for a,b in s['lists']] or l)
    print(un.most_common(40)); print(C.Counter(c[2] for s in S for _,b in s['lists'] for c in b).most_common(70))
    json.dump(S,open('bulb.json','w'),ensure_ascii=False)
