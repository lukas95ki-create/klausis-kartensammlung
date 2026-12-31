# Fehlende Sets sammeln (ohne Bilder zu prüfen) -> neu.json
import json,re,unicodedata,collections as C
P,W,A,K=json.load(open('r.json')); S=json.load(open('bulb.json'))
have={l:{s['id'].lower() for s in K[l]} for l in K}
ja=json.load(open('../sets-ja.json')); norm=lambda x:re.sub(r'[\W_]','',unicodedata.normalize('NFKC',x or '')).lower()
byname={norm(s['name']):s['id'] for s in ja}
B={}
for s in S:
    jn=[x.strip() for x in s['ja'].split('•')]; en=[x.strip() for x in s['n'].split('•')]
    if 'Diamond Collection' in s['n']: jn=['ダイヤモンドコレクション','パールコレクション']; en=['Diamond Collection','Pearl Collection']
    for j,e in zip(jn,en):
        l=[b for a,b in s['lists'] if norm(a)==norm(e)] or [b for a,b in s['lists'] if norm(e)in norm(a)]
        if s['n']=='ADV Expansion Pack': l=[b for a,b in s['lists'] if a=='Expansion Pack']
        l=l[-1] if l else None; i=byname.get(norm(j))
        if s['n']=='ADV Expansion Pack': i='ADV1'
        B[(j,e)]=(i,l,s)
ok=set()
for (j,e),(i,l,s) in B.items():
    if i and i.lower() in have['ja']: ok.add(i); continue
    print(i,'|',j,'|',e,'|',s['d'],'|',l and len(l),l and l[0],l and sum(c[0]=='None' for c in l))
print('tcgdex-Sets ohne Bulbapedia:',[(s['id'],s['name']) for s in ja if s['id'].lower() not in have['ja'] and s['id'] not in {v[0] for v in B.values()} and not s['id'].startswith('CS')])
print(len(have['ja']),'japan. IDs',sorted(s['id'] for s in K['ja']))
