import numpy as np,cv2,sys,time,math,zlib,os
LG=['de','en','ja','ko','zh','tw']; rng=np.random.default_rng()
B0,B1,B2=0,60,196 # Namenszeile 0-60, Textteil 196-400
def schnitt(x): return np.concatenate([x[B0:B1],x[B2:]],0)
YY,XX=np.mgrid[-1:1:400j,-1:1:288j].astype(np.float32) if 0 else [v.astype(np.float32) for v in np.meshgrid(np.linspace(-1,1,400),np.linspace(-1,1,288),indexing='ij')]
NO=None
def aug(x,s=1.):
    global NO; u=lambda a,b:rng.uniform(a,b)
    if NO is None: NO=rng.normal(0,1,(900,800)).astype(np.float32); 
    f=u(.45,1) if rng.random()<.55 else u(.9,1.3); w,h=int(288*f),int(400*f); a=rng.normal(0,.022)*s; k=u(.94,1.06)
    q=np.float32([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])*[w*k,h*k*u(.98,1.02)]; q=q@np.float32([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])+[w/2+u(-.045,.045)*w*s,h/2+u(-.035,.035)*h*s]+rng.normal(0,.011*w*s,(4,2))
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[288,0],[288,400],[0,400]]),q.astype(np.float32))
    x=x if f>.75 else cv2.GaussianBlur(x,(0,0),.32/f)
    if rng.random()<.5: y=cv2.warpPerspective(x,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    else: y=cv2.warpPerspective(x,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=float(u(0,255)))
    sg=u(0,1.5)*min(f,1)
    if sg>.25: y=cv2.GaussianBlur(y,(0,0),sg)
    if rng.random()<.2:
        l=int(rng.integers(2,5)); y=cv2.blur(y,(l,1) if rng.random()<.5 else (1,l))
    if rng.random()<.3: z=y.astype(np.float32); y=np.clip(z+u(.3,1.6)*(z-cv2.GaussianBlur(z,(0,0),u(.8,2.5))),0,255).astype(np.uint8)
    if rng.random()<.35: y=cv2.imdecode(cv2.imencode('.jpg',y,[1,int(u(35,90))])[1],0)
    y=cv2.resize(y,(288,400),interpolation=cv2.INTER_LINEAR if f<1 else cv2.INTER_AREA).astype(np.float32)
    y=255*(y/255)**math.exp(u(-.6,.6)); y*=1+u(-.35,.35)*YY+u(-.35,.35)*XX
    for _ in range(2):
        if rng.random()<.35: y+=u(0,190)*np.exp(-((XX-u(-1,1))/u(.08,.5))**2-((YY-u(-1,1))/u(.08,.5))**2)
    if rng.random()<.3: y+=np.sin((XX*u(-1,1)+YY*u(-1,1))*u(4,60)+u(0,6))*u(0,26)
    for _ in range(3):
        if rng.random()<.3: cx,cy=u(0,288),u(0,400); bw,bh=u(8,45),u(8,50); y[int(max(0,cy-bh)):int(cy+bh),int(max(0,cx-bw)):int(cx+bw)]=u(0,255)
    i,j=rng.integers(0,500),rng.integers(0,500); y=y*u(.7,1)+u(0,40)+NO[i:i+400,j:j+288]*u(1,9)
    return schnitt(np.clip(y,0,255)).astype(np.uint8)
def arbeit(q,idx,seed,B):
    global rng; rng=np.random.default_rng(seed); cv2.setNumThreads(1); X=np.load('l3.npy',mmap_mode='r')
    while 1:
        xs=[];ys=[]
        for k in range(6):
            for i in rng.choice(idx[k],(17,17,8,8,11,11)[k]): xs.append(aug(np.array(X[i]))); ys.append(k)
        q.put((np.stack(xs),np.array(ys)))
import torch,torch.nn as nn,torch.nn.functional as F
def c(i,o,k,st): return nn.Sequential(nn.Conv2d(i,o,k,st,k//2,bias=False),nn.BatchNorm2d(o))
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.a=c(1,16,5,2); s.b=c(16,32,3,2); s.d=c(32,48,3,2); s.e=c(48,64,3,1); s.f=c(64,96,3,2); s.g=c(96,96,3,1); s.o=nn.Conv2d(96,7,1); s.drop=nn.Dropout2d(.1)
    def forward(s,x):
        for m in(s.a,s.b,s.d,s.e,s.f): x=F.relu(m(x))
        x=x+F.relu(s.g(x)); o=s.o(s.drop(x)).float().flatten(2); w=o[:,6:].softmax(-1); return (o[:,:6]*w).sum(-1)
def norm(x): x=x.float(); m=x.mean((1,2,3),keepdim=True); return (x-m)/(x.std((1,2,3),keepdim=True)+8)
def laden():
    L=[l.split('\t') for l in open('l3.txt').read().split('\n')[:-1]]; y=np.array([LG.index(l[0]) for l in L]); h=np.array([zlib.crc32('|'.join(l[:3]).encode())%100 for l in L]); return L,y,h
def ev(net,X,y,va):
    global rng; rng=np.random.default_rng(5); net.eval(); C=np.zeros((6,6),int)
    with torch.no_grad(),torch.autocast('cpu',torch.bfloat16):
        for i in range(0,len(va),64):
            j=va[i:i+64]; p=net(norm(torch.from_numpy(np.stack([aug(np.array(X[q])) for q in j])[:,None])).to(memory_format=torch.channels_last)).argmax(1).numpy()
            np.add.at(C,(y[j],p),1)
    net.train(); return C
if __name__=='__main__':
    import multiprocessing as mp; torch.set_num_threads(4); torch.manual_seed(1); mins=float(sys.argv[1]); out=sys.argv[2]; init=sys.argv[3] if len(sys.argv)>3 else None
    L,y,h=laden(); X=np.load('l3.npy',mmap_mode='r'); va=np.where(h<4)[0]; idx=[np.where((h>=4)&(y==k))[0] for k in range(6)]; net=Net()
    if init: net.load_state_dict(torch.load(init))
    net=net.to(memory_format=torch.channels_last); print('Gewichte',sum(p.numel() for p in net.parameters()),'je Sprache',[len(i) for i in idx],'Prüfung',len(va),flush=True)
    q=mp.Queue(8); W=[mp.Process(target=arbeit,args=(q,idx,int(time.time())+k,12),daemon=True) for k in range(3)]; [w.start() for w in W]
    lr=2e-3 if init else 4e-3; opt=torch.optim.AdamW(net.parameters(),lr=lr,weight_decay=1e-2); em={k:v.clone() for k,v in net.state_dict().items()}; t0=time.time(); it=0; T=mins*60; run=2; wart=0; nxt=60
    while (e:=(time.time()-t0)/T)<1:
        for g in opt.param_groups: g['lr']=lr*min(1,(it+1)/100)*(.5+.5*math.cos(math.pi*e))+1e-5
        t=time.time(); x,l=q.get(); wart+=time.time()-t; x=norm(torch.from_numpy(x[:,None])).to(memory_format=torch.channels_last)
        with torch.autocast('cpu',torch.bfloat16): o=net(x)
        l=F.cross_entropy(o.float(),torch.from_numpy(l),label_smoothing=.02); opt.zero_grad(); l.backward(); opt.step(); run=.98*run+.02*l.item(); it+=1; d=min(.998,it/(it+20))
        for k,v in net.state_dict().items(): em[k]=em[k]*d+v*(1-d) if v.is_floating_point() else v.clone()
        if time.time()-t0>nxt: nxt+=60; print(f'{time.time()-t0:.0f}s',it,round(run,3),f'{it*72/(time.time()-t0):.0f} Bilder/s, gewartet {wart:.0f}s',flush=True); torch.save(em,out)
    torch.save(em,out); [w.terminate() for w in W]; net.load_state_dict(em); C=ev(net,X,y,va); print(C); print('richtig',round(C.trace()/C.sum(),4),flush=True)
