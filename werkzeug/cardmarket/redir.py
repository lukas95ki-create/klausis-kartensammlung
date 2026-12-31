import json,re,sys,concurrent.futures as F,os
src=open('sb.py').read(); exec(src[:src.index('def clean')])
T=json.load(open('links.json')); R=json.load(open('redir.json')) if os.path.exists('redir.json') else {}
T=[t for t in T if t not in R and '#' not in t]
def g(b):
    r=api(action='query',titles='|'.join(b),redirects=1); q=r.get('query')
    if not q: return {}
    n={x['from']:x['to'] for x in q.get('normalized',[])}; d={x['from']:x['to'] for x in q.get('redirects',[])}; miss={p['title'] for p in q.get('pages',{}).values() if 'missing' in p}
    o={}
    for t in b:
        a=n.get(t,t); a=d.get(a,a); a=d.get(a,a); o[t]=None if a in miss else a
    return o
with F.ThreadPoolExecutor(6) as ex:
    for o in ex.map(g,[T[i:i+50] for i in range(0,len(T),50)]): R.update(o)
json.dump(R,open('redir.json','w'),ensure_ascii=False); print(len(T),len(R),sum(v is None for v in R.values()),list(R.items())[::900])
