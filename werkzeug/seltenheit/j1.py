# Japanische Karten mit Bulbapedia-Titel; Weiterleitung -> englische Karte (batch 50)
import json,re,urllib.request as u,urllib.parse as p,time
from concurrent.futures import ThreadPoolExecutor as TP
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from b1 import page,split,nm
def full(t):
    o=[]
    for part in re.split(r'(?=\{\{Setlist/\w*header)',page(t),flags=re.I)[1:]:
        h=re.search(r'title=((?:\{\{[^}]*\}\}|[^|}])*)',part); cs=[]
        for e in re.findall(r'\{\{Setlist/\w*entry\|(.*)\}\}',part,flags=re.I):
            f=split(e)
            k=next((i for i,x in enumerate(f[1:4],1) if '{{TCG ID' in x or '[[' in x),1)
            if len(f)<=k: continue
            m=re.search(r'\{\{TCG ID\|([^|}]*)\|([^|}]*)\|([^|}]*)',f[k]); l=re.search(r'\[\[([^\]|]*)',f[k])
            cs.append([f[0].strip(),nm(f[k]),f[k+3].strip() if len(f)>k+3 else '',f'{m[2]} ({m[1]} {m[3]})' if m else (l[1] if l else ''),nm(f[k+4]) if len(f)>k+4 else '',nm(f[k+1]) if len(f)>k+1 else ''])
        o.append((re.sub(r'[{}]|TCG\|','',h[1]) if h else '',cs))
    return o
if __name__=='__main__':
    from n1 import B,have
    J=[];seen=set()
    for (j,e),(i,l,s) in B.items():
        if not l or (i and i.lower() in have['ja'] ): continue
        L=full(s['link']+' (TCG)'); L=[b for a,b in L if len(b)==len(l) and b[0][0]==l[0][0]]
        J.append([i,j,e,s['d'],L[-1]])
    for t in ['BW-P','DP-P','DPt-P','L-P','PCG-P','ADV-P','P','T','J','PLAY','PPP','Unnumbered']:
        L=full(t+' Promotional cards (TCG)'); J.append([t,t,t+' Promos','',sum([b for a,b in L],[])])
    for t,e in [("Team Rocket's Ambition",50),('BREAK Starter Pack',77)]: J.append([t,t,t,'',[b for a,b in full(t+' (TCG)') if len(b)==e][0]])
    T=sorted({c[3] for s in J for c in s[4] if c[3]}); print(len(J),sum(len(s[4]) for s in J),len(T))
    def go(b):
        for _ in range(3):
            try: d=json.load(u.urlopen(u.Request('https://bulbapedia.bulbagarden.net/w/api.php',data=p.urlencode(dict(action='query',titles='|'.join(b),redirects=1,format='json')).encode(),headers={'User-Agent':'set-check/1'}),timeout=30)); return {x['from']:x['to'] for x in d['query'].get('normalized',[])+d['query'].get('redirects',[])}
            except Exception as e: time.sleep(2); r=e
        print('fehler',r); return {}
    M={}
    with TP(4) as t: 
        for r in t.map(go,[T[i:i+50] for i in range(0,len(T),50)]): M|=r
    json.dump([J,M],open('j1.json','w'),ensure_ascii=False); print(len(M))
    for s in J: print(s[0],s[2],len(s[4]),sum(M.get(c[3],c[3])!=c[3] for c in s[4]),s[4][0],M.get(s[4][0][3]))
