import json,numpy as np,collections as C
P,W,A,K=json.load(open('r.json'));R='/home/user/klausis-kartensammlung/scan/'
def idx(l):
    b=open(R+l+'.bin','rb').read(); n,D=np.frombuffer(b,np.int32,2); V=np.frombuffer(b[-n*D:],np.int8).reshape(n,D).astype(np.float32); V/=np.linalg.norm(V,axis=1,keepdims=True); o={};i=0
    for s,cs in json.load(open(R+l+'.json')):
        ks=cs.split('\n'); o[s]=(ks,V[i:i+len(ks)]); i+=len(ks)
    return o
k,j=idx('ko'),idx('ja'); fix={};same=0;uns=[];per=C.Counter()
from scipy.optimize import linear_sum_assignment as lsa
for s in k:
    if s not in j: continue
    q=k[s][1]@j[s][1].T; pos={x:i for i,x in enumerate(j[s][0])}
    a,b=lsa(-q)
    for i,m in zip(a,b):
        n=k[s][0][i]; o=pos.get(n); so=q[i,o] if o is not None else -1
        if m==o or q[i,m]-so<.12: same+=1; continue
        if q[i,m]>.8: fix[f'{s}|{n}']=j[s][0][m]; per[s]+=1
        else: uns.append((s,n,round(float(q[i,m]),2),round(float(so),2)))
print('gleich',same,'falsch benannt',len(fix),'unklar',len(uns),per.most_common(12)); print(uns[:12])
N={f"{s['id']}|{c[0]}":c for s in K['ja'] for c in s['c']}
ch=[(a,N[a][1],'->',N[a.split('|')[0]+'|'+b][1]) for a,b in fix.items() if a in N and N[a][1]!=N[a.split('|')[0]+'|'+b][1]]
print(len(ch),ch[::max(1,len(ch)//14)])
json.dump(fix,open('kofix.json','w'))
import urllib.request as u,io
from PIL import Image
o=Image.new('RGB',(6*170,2*240))
for x,(a,*_) in enumerate(ch[::len(ch)//6][:6]):
    s,n=a.split('|'); ko=next(c for t in K['ko'] if t['id']==s for c in t['c'] if str(c[0])==n)
    for y,url in enumerate([f'https://pokemoncard.co.kr/public-assets/home/data/cards.image_www/data/wmimages/{ko[2][1:]}.webp',f'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpc/{N[s+"|"+fix[a]][2][1:]}_SM.png']):
        o.paste(Image.open(io.BytesIO(u.urlopen(u.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read())).convert('RGB').resize((168,235)),(x*170,y*240))
o.save('ko.png')
