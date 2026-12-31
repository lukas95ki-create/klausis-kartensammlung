import json,re,urllib.request,urllib.parse,collections as C,concurrent.futures as F
S='../cm/'; L=json.load(open(S+'left.json')); E=json.load(open(S+'exp.json'))
P=C.defaultdict(list); [P[str(p['idExpansion'])].append(p) for p in json.load(open(S+'products_singles_6.json'))['products']]
N=C.defaultdict(list); [N[str(p['idExpansion'])].append(p['name']) for p in json.load(open(S+'products_nonsingles_6.json'))['products']]
def api(**k):
    k['format']='json'; u='https://bulbapedia.bulbagarden.net/w/api.php?'+urllib.parse.urlencode(k)
    for t in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25))
        except Exception as e: x=e
    return {}
def clean(n): return re.sub(r'\s+',' ',re.sub(r'\b(Booster Box|Jumbo Booster|Booster|Box Set|Coin|\d+-Pack Blister|\(Set [AB]\)|\(1 Card\))\b.*$','',n)).strip(' :-')
def go(i):
    n=[x for x in N[i] if 'Coin' not in x] or N[i]
    if not n or E[i].get('code') or n[0].startswith(('WCD','CS','Play!')): return i,None
    q=clean(n[0]) or n[0]; r=api(action='query',list='search',srsearch=q+' TCG',srlimit=4)
    return i,(q,[x['title'] for x in r.get('query',{}).get('search',[])])
un=[i for i,x in L.items() if not x['t']]
with F.ThreadPoolExecutor(4) as ex: R=dict(ex.map(go,un))
json.dump(R,open('sb.json','w'),ensure_ascii=False)
for i,r in R.items():
    if r: print(i,len(P[i]),r[0],'=>',' ; '.join(r[1][:3])[:140])
