import json,re,urllib.request as u,urllib.parse as p,os
def page(t):
    f='bp/'+re.sub(r'\W','_',t)+'.txt'; os.makedirs('bp',exist_ok=True)
    if os.path.exists(f): return open(f,encoding='utf8').read()
    q=u.Request('https://bulbapedia.bulbagarden.net/w/api.php?'+p.urlencode(dict(action='parse',page=t,prop='wikitext',format='json',redirects=1)),headers={'User-Agent':'set-check/1'})
    d=json.load(u.urlopen(q,timeout=30)); w=d.get('parse',{}).get('wikitext',{}).get('*',''); open(f,'w',encoding='utf8').write(w); return w
