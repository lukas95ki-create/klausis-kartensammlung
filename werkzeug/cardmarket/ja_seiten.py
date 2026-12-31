import json,re,sys,concurrent.futures as F
exec(open('sb.py').read().split('def go(i)')[0])
heim=json.load(open('heim.json')); A=json.load(open('alle2.json')); al=set(A['ja'])
J0={}
want=[e for e,(l,ss) in heim.items() if l=='ja' and sum(p['idProduct'] not in al for p in P[e])>0]
def hol(e):
    c=[]
    for n in N[e]:
        q=clean(n); 
        if q and q not in c: c.append(q)
    for q in c[:4]:
        q=re.sub(r'^(?:SV|S|SM|XY|M)\w*: ','',q)
        for t in (q+' (TCG)',q):
            r=api(action='query',titles=t,redirects=1,prop='revisions',rvprop='content',rvslots='main'); pg=list(r.get('query',{}).get('pages',{}).values())
            if pg and 'revisions' in pg[0]:
                w=pg[0]['revisions'][0]['slots']['main']['*']
                if re.search(r'etlist|ecklist',w): return e,q,pg[0]['title'],w
    return e,(c or [''])[0],None,None
with F.ThreadPoolExecutor(5) as ex: R=list(ex.map(hol,want))
json.dump({e:[q,t,w] for e,q,t,w in R},open('ja_seiten.json','w'),ensure_ascii=False)
for e,q,t,w in R: print(e,heim[e][1],len(P[e]),q,'=>',t,re.findall(r'\{\{\w*[Ll]ist/header\w*\|[^}]*title=([^|}]*)',w or '')[:5])
