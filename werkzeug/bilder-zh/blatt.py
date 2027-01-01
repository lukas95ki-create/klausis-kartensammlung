import json,urllib.request as u,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
g=json.load(open('gut.json')); B={k.split('/uploads/')[1].rsplit('.',1)[0]:k for k in json.load(open('liste.json'))}; it=[(k,v[0]) for k,v in g.items()]
def f(a):
    try: return a,cv2.imdecode(np.frombuffer(u.urlopen(u.Request(B[a[1]],headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read(),np.uint8),1)
    except Exception as e: return a,None
R=[]
with T(6) as e: R=list(e.map(f,it))
print(sum(i is None for _,i in R)); Z=[]
for (k,n),i in R:
    if i is None: print('fehlt',n); continue
    j=cv2.resize(i,(600,838)); t=np.full((150,300,3),255,np.uint8); t[:66]=cv2.resize(j[772:838,20:320],(300,66)); t[66:126]=cv2.resize(j[20:100,60:460],(300,60)); cv2.putText(t,n[:38],(3,143),0,.4,(0,0,200),1); Z.append(t)
while len(Z)%6: Z.append(np.full((150,300,3),255,np.uint8))
cv2.imwrite('blatt.png',np.vstack([np.hstack(Z[i:i+6]) for i in range(0,len(Z),6)]))
