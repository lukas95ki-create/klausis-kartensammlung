"""Berechnet aus den geladenen Bildern die Fingerabdrücke für den Scanner.
python3 werkzeug/2-abdruecke.py <ordner mit bilder.raw>   (braucht numpy, scipy, opencv-python-headless und node)
Gelernt wird, welche Bildmerkmale Karten unterscheiden und bei schiefen, unscharfen, spiegelnden Fotos stabil bleiben (LDA)."""
import sys,os,json,subprocess,numpy as np,cv2
from scipy.linalg import eigh
src=sys.argv[1]; root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); D=96
names=open(src+'/index.txt',encoding='utf8').read().split('\n')[:-1]
raw=np.memmap(src+'/bilder.raw',np.uint8,'r').reshape(-1,88,63,3); assert len(raw)==len(names)
pos={n:i for i,n in enumerate(names)}
def feat(a):  # genau wie feat() in scan.js
    a=a.astype(np.float32); n=len(a); r,g,b=a[...,0],a[...,1],a[...,2]; Y=.299*r+.587*g+.114*b
    y=Y.reshape(n,22,4,21,3).mean((2,4)).reshape(n,-1); m=y.mean(1,keepdims=True); y=y-m; s=np.sqrt((y*y).mean(1,keepdims=True))+4
    o=[y/s]
    for c in (b-Y,r-Y):
        c=c.reshape(n,11,8,9,7).mean((2,4)).reshape(n,-1); o.append((c-c.mean(1,keepdims=True))/s)
    return np.concatenate(o,1)
rng=np.random.default_rng(1)
def foto(im):
    h,w=88,63; big=cv2.copyMakeBorder(im,20,20,20,20,cv2.BORDER_CONSTANT,value=rng.integers(0,256,3).tolist())
    q=np.float32([[20,20],[83,20],[83,108],[20,108]])+rng.normal(0,1.6,(4,2)).astype(np.float32)+rng.normal(0,1.3,2).astype(np.float32)
    x=cv2.warpPerspective(big,cv2.getPerspectiveTransform(q,np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h)).astype(np.float32)
    if rng.random()<.6: x=cv2.GaussianBlur(x,(0,0),rng.uniform(.3,1.3))
    x=255*(x/255)**rng.uniform(.6,1.7); x*=rng.uniform(.8,1.15,3)*rng.uniform(.55,1.15)
    yy,xx=np.mgrid[0:h,0:w]
    a=rng.uniform(0,6.3); x*=(1+rng.uniform(0,.35)*((np.cos(a)*(xx/w-.5)+np.sin(a)*(yy/h-.5))*2))[...,None]
    if rng.random()<.6:
        gx,gy,sx,sy=rng.uniform(0,w),rng.uniform(0,h),rng.uniform(4,22),rng.uniform(4,30)
        x+=(rng.uniform(40,200)*np.exp(-((xx-gx)/sx)**2-((yy-gy)/sy)**2))[...,None]
    x=x*rng.uniform(.75,1)+rng.uniform(0,35)
    return np.clip(x+rng.normal(0,5,x.shape),0,255).astype(np.uint8)
F=np.concatenate([feat(raw[i:i+4000]) for i in range(0,len(raw),4000)]).astype(np.float32)
mean=F.mean(0); St=np.cov(F.T)
pick=rng.choice(len(raw),min(len(raw),14000),replace=False)
W=feat(np.stack([foto(np.ascontiguousarray(raw[i])) for i in pick for _ in range(2)]))-np.repeat(F[pick],2,0)
Sw=W.T@W/len(W); Sw+=np.eye(len(Sw))*np.trace(Sw)/len(Sw)*.02
v,V=eigh(St,Sw,subset_by_index=[len(St)-D,len(St)-1]); print('Trennschärfe',v[::-1][[0,10,50,95]].round(1))
M=(V.T).astype(np.float32); P=(F-mean)@M.T; P/=np.linalg.norm(P,axis=1,keepdims=True); Q=np.clip(np.round(P*127*1.0),-127,127).astype(np.int8)
# Reihenfolge der Karten aus dem Katalog
js="globalThis.window=globalThis;const fs=require('fs');for(const l of ['de','en','ja','ko','zh','tw'])(0,eval)(fs.readFileSync(process.argv[1]+'/katalog/'+l+'.js','utf8'));const o={};for(const l in KATALOG){const cm=c=>String(c[7]||'').startsWith('cm'),reg=new Set(KATALOG[l].flatMap(s=>s.c.filter(c=>c[4]!=='bsp'&&!cm(c)).map(c=>c[2])));o[l]=KATALOG[l].map(s=>[s.id,s.c.filter(c=>c[4]!=='bsp'&&(!cm(c)||!reg.has(c[2]))).map(c=>[String(c[7]||c[0]),c[2]||c[6]||''])]).filter(x=>x[1].length)}process.stdout.write(JSON.stringify(o))"
kat=json.loads(subprocess.check_output(['node','-e',js,root]))
os.makedirs(root+'/scan',exist_ok=True)
for l,sets in kat.items():
    keys,rows=[],[]
    for sid,cs in sets:
        ok=[(k,pos[u]) for k,u in cs if u in pos]
        if ok: keys.append([sid,'\n'.join(k for k,_ in ok)]); rows+=[i for _,i in ok]
    with open(f'{root}/scan/{l}.bin','wb') as f:
        f.write(np.int32([len(rows),D]).tobytes()+mean.astype(np.float32).tobytes()+M.tobytes()+Q[rows].tobytes())
    json.dump(keys,open(f'{root}/scan/{l}.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print(l,len(rows),'von',sum(len(c) for _,c in sets))
