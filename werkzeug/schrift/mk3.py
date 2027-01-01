# Testaufnahmen in Kameragröße: Karten, die nicht zum Lernen dienten. Je Karte ein Kamerabild 547x763 (RGB) dazu die Lage in Rahmenpunkten
import sys,json,random,subprocess,zlib,numpy as np,cv2,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as TP
S='/tmp/claude-0/s/866578010529/scratchpad/'; l=sys.argv[1]; N=int(sys.argv[2]); random.seed(11); rng=np.random.default_rng('de en ja ko zh tw'.split().index(l)+20)
js="globalThis.window=globalThis;const fs=require('fs');const l=process.argv[1],R='/home/user/klausis-kartensammlung/';(0,eval)(fs.readFileSync(R+'katalog/'+l+'.js','utf8'));const h=fs.readFileSync(R+'index.html','utf8');const url=new Function(h.match(/const enc=.*\\n/)[0]+h.match(/function url\\([\\s\\S]*?\\n}/)[0]+'return url')();process.stdout.write(JSON.stringify(KATALOG[l].flatMap(s=>s.c.filter(c=>c[2]&&!c[4]&&!String(c[7]||'').startsWith('cm')).map(c=>[l,s.id,String(c[7]||c[0]),url(c[2],1)]))))"
cs=json.loads(subprocess.check_output(['node','-e',js,l])); lern={tuple(x.split('\t')[:3]) for x in open(S+'spr/lern.txt') if zlib.crc32('|'.join(x.split('\t')[:3]).encode())%100>=7}
cs=[c for c in cs if tuple(c[:3]) not in lern]; random.shuffle(cs)
def get(c):
    try: i=cv2.imdecode(np.frombuffer(u.urlopen(u.Request(c[3],headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read(),np.uint8),1); return ('|'.join(c[:3]),i) if i is not None and i.shape[0]>i.shape[1] else None
    except Exception: return
if l in('ja','zh') and len(sys.argv)>3: # Bilder aus einer Quelle, die nie zum Lernen diente
    import glob; R=[('?',cv2.imread(f)) for f in sorted(glob.glob(S+'spr/fremd/'+l+'_*'))]; R=[r for r in R if r[1] is not None and r[1].shape[0]>r[1].shape[1]][:N]
else:
    if l=='ko': k0=set(json.load(open(S+'spr/t_ko.man'))); cs=[c for c in cs if '|'.join(c[:3]) in k0]
    with TP(16) as p: R=[r for r in p.map(get,cs[:int(N*1.15)]) if r][:N]
WZ=np.load(S+'spr/wz2.npy')
def sauber(i):
    if l!='ko' or i.shape[1]<860: return i
    a=cv2.resize(WZ,(i.shape[1],i.shape[0]),interpolation=cv2.INTER_LINEAR)[...,None]; return ((i-255*a)/(1-a)).clip(0,255).astype(np.uint8)
R=[(k,sauber(i)) for k,i in R]
def scene(im,W,H,cx,cy,w):
    h=w*88/63; bg=cv2.resize(rng.integers(30,220,(6,5,3)).astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)*rng.uniform(.3,1)+rng.normal(0,9,(H,W,3))
    s=np.float32([[0,0],[im.shape[1],0],[im.shape[1],im.shape[0]],[0,im.shape[0]]]); a=np.radians(rng.normal(0,2.2)); c=np.float32([[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]]); r=np.float32([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    q=c@r.T+[cx,cy]+rng.normal(0,.015*w,(4,2))
    if im.shape[1]>w*1.6: im=cv2.resize(im,None,fx=w*1.3/im.shape[1],fy=w*1.3/im.shape[1],interpolation=cv2.INTER_AREA); s=np.float32([[0,0],[im.shape[1],0],[im.shape[1],im.shape[0]],[0,im.shape[0]]])
    M=cv2.getPerspectiveTransform(s,q.astype(np.float32)); k=cv2.warpPerspective(im,M,(W,H)).astype(np.float32); m=cv2.warpPerspective(np.ones(im.shape[:2],np.float32),M,(W,H))[...,None]
    yy,xx=np.mgrid[0:H,0:W]
    if rng.random()<.5: k+=(rng.uniform(60,190)*np.exp(-((xx-cx-rng.uniform(-.4,.4)*w)/(rng.uniform(.08,.25)*w))**2-((yy-cy-rng.uniform(-.5,.5)*h)/(rng.uniform(.08,.4)*w))**2))[...,None]
    o=bg*(1-m)+k*m; o=255*(np.clip(o,0,255)/255)**rng.uniform(.75,1.4)*rng.uniform(.85,1.12,3)*rng.uniform(.6,1.1)
    o=cv2.GaussianBlur(o,(0,0),rng.uniform(.3,.006*w)); o=np.clip(o+rng.normal(0,6,o.shape),0,255).astype(np.uint8); return cv2.imdecode(cv2.imencode('.jpg',o,[1,80])[1],1)
l2=l+('x' if len(sys.argv)>3 else '2' if l=='ko' else '')
f=open(S+f'spr/t_{l2}.raw','wb')
for k,im in R: f.write(cv2.cvtColor(scene(im,547,763,273+rng.normal(0,14),382+rng.normal(0,16),420*rng.uniform(.9,1.06)),cv2.COLOR_BGR2RGBA).tobytes())
json.dump([k for k,_ in R],open(S+f'spr/t_{l2}.man','w')); print(l,len(R))
