import torch,torch.nn as nn,torch.nn.functional as F,numpy as np,sys,time,math,zlib,cv2
torch.manual_seed(1); LG=['de','en','ja','ko','zh','tw']; mins=float(sys.argv[1]); out=sys.argv[2]; init=sys.argv[3] if len(sys.argv)>3 else None
L=[l.split('\t') for l in open('lern.txt').read().split('\n')[:-1]]; X=np.memmap('lern.raw',np.uint8,'r').reshape(-1,400,288); n=min(len(L),len(X)); L=L[:n]; X=torch.from_numpy(np.array(X[:n]))
y=torch.tensor([LG.index(l[0]) for l in L]); h=np.array([zlib.crc32('|'.join(l[:3]).encode())%100 for l in L]); va=torch.from_numpy(np.where(h<7)[0]); tr=[torch.from_numpy(np.where((h>=7)&(y.numpy()==k))[0]) for k in range(6)]
hp=np.load('hp.npy'); hj=cv2.GaussianBlur(hp,(0,0),5); yy,xx=np.mgrid[0:400,0:288]; band=(np.abs(yy-(248-.40*xx))<26); m=np.clip((hp-3)/18,0,1)*band; WM=torch.from_numpy(m.astype(np.float32)); BAND=torch.from_numpy(cv2.GaussianBlur(band.astype(np.float32),(0,0),3))
class Net(nn.Module):
    def __init__(s):
        super().__init__(); c=lambda i,o,k,st,g=1:nn.Sequential(nn.Conv2d(i,o,k,st,k//2,groups=g,bias=False),nn.BatchNorm2d(o))
        s.a=c(1,12,5,2); s.b=c(12,24,3,2); s.d1=c(24,24,3,1,24); s.p1=c(24,40,1,1); s.d2=c(40,40,3,2,40); s.p2=c(40,72,1,1); s.d3=c(72,72,3,1,72); s.p3=c(72,72,1,1); s.d4=c(72,72,3,1,72); s.p4=c(72,72,1,1); s.o=nn.Conv2d(72,7,1)
    def forward(s,x):
        r=F.relu; x=r(s.a(x)); x=r(s.b(x)); x=r(s.p1(s.d1(x))); x=r(s.p2(s.d2(x))); x=x+r(s.p3(s.d3(x))); x=x+r(s.p4(s.d4(x))); o=s.o(x).flatten(2); w=o[:,6:].softmax(-1); return (o[:,:6]*w).sum(-1)
def norm(x): m=x.mean((1,2,3),keepdim=True); return (x-m)/(x.std((1,2,3),keepdim=True)+8)
R=torch.rand
def aug(x,lab,s=1.):
    B=len(x); x=x[:,None].float(); u=lambda a,b,*sh:a+(b-a)*R(B,*(sh or (1,1,1)))
    # Wasserzeichen der koreanischen Bilder auch auf die anderen legen, damit es nichts verrät; Streifen manchmal bei allen abdecken
    nk=(lab!=3)&(R(B)<.75); x=x+(255-x)*WM*u(.25,.6)*nk[:,None,None,None]
    cov=(R(B)<.35)[:,None,None,None]*BAND; x=x*(1-cov)+u(30,230)*cov
    # Lage
    a=u(-.045,.045)[:,0,0,0]*s; k=1+u(-.05,.05)[:,0,0,0]*s; k2=k*(1+u(-.02,.02)[:,0,0,0]*s); z=torch.zeros(B); th=torch.stack([torch.stack([k*torch.cos(a),-k*torch.sin(a)*400/288,u(-.05,.05)[:,0,0,0]*s],1),torch.stack([k2*torch.sin(a)*288/400,k2*torch.cos(a),u(-.04,.04)[:,0,0,0]*s],1)],1)
    # zufällig gröber auflösen (weiter weg, unscharf)
    f=float(R(1))*.5+.5 if R(1)<.6 else 1.; hh,ww=int(400*f),int(288*f)
    g=F.affine_grid(th,(B,1,hh,ww),align_corners=False); g=g+(R(B,1,1,2)-.5)*.05*g.flip(-1)*g*s
    if f<1: x=F.avg_pool2d(x,3,1,1)*(1-f)+x*f
    x=F.grid_sample(x,g,padding_mode='border',align_corners=False)
    sg=float(R(1))*1.1
    if sg>.25:
        t=torch.arange(-3,4).float(); q=torch.exp(-t*t/2/sg/sg); q/=q.sum(); x=F.conv2d(F.conv2d(x,q.view(1,1,1,7),padding=(0,3)),q.view(1,1,7,1),padding=(3,0))
    if R(1)<.25: # Verwackeln
        l=int(R(1)*3)+2; d=R(1)<.5; x=F.conv2d(x,torch.ones(1,1,1,l)/l,padding='same') if d else F.conv2d(x,torch.ones(1,1,l,1)/l,padding='same')
    if f<1: x=F.interpolate(x,(400,288),mode='bilinear',align_corners=False)
    x=255*(x.clamp(0,255)/255)**torch.exp(u(-.5,.5)); Y,Xx=torch.meshgrid(torch.linspace(-1,1,400),torch.linspace(-1,1,288),indexing='ij')
    x=x*(1+u(-.35,.35)*Y+u(-.35,.35)*Xx)
    gl=torch.exp(-((Xx-u(-1,1))/u(.08,.5))**2-((Y-u(-1,1))/u(.08,.5))**2); x=x+gl*u(0,190)*(R(B)<.6)[:,None,None,None]
    st=torch.sin((Xx*u(-1,1)+Y*u(-1,1))*u(4,40)+u(0,6))*u(0,26)*(R(B)<.35)[:,None,None,None]; x=x+st
    for _ in range(2):
        bx=((Xx-u(-1,1)).abs()<u(.05,.3))&((Y-u(-1,1)).abs()<u(.05,.25)); bx=bx&(R(B)<.3)[:,None,None,None]; x=torch.where(bx,u(0,255).expand_as(x),x)
    x=x*u(.75,1.)+u(0,35)+torch.randn_like(x)*u(1,9); return x.clamp(0,255)
def ev(net,s=1.,N=None):
    net.eval(); C=torch.zeros(6,6,dtype=int); torch.manual_seed(99)
    with torch.no_grad():
        for i in range(0,len(va),48):
            j=va[i:i+48]; p=net(norm(aug(X[j],y[j],s))).argmax(1)
            for a,b in zip(y[j],p): C[a,b]+=1
    net.train(); return C
if __name__=='__main__':
    net=Net()
    if init: net.load_state_dict(torch.load(init))
    print('Gewichte',sum(p.numel() for p in net.parameters()),'Bilder',n,'Prüfung',len(va),flush=True)
    opt=torch.optim.AdamW(net.parameters(),lr=3e-3,weight_decay=2e-3); t0=time.time(); it=0; T=mins*60; run=0
    while (e:=(time.time()-t0)/T)<1:
        for g in opt.param_groups: g['lr']=(3e-3 if not init else 1.5e-3)*min(1,(it+1)/60)*(.5+.5*math.cos(math.pi*e))+1e-5
        j=torch.cat([t[torch.randint(len(t),(8,))] for t in tr]); l=F.cross_entropy(net(norm(aug(X[j],y[j]))),y[j],label_smoothing=.03); opt.zero_grad(); l.backward(); opt.step(); run=.97*run+.03*l.item() if it else l.item(); it+=1
        if it%200==0: print(it,f'{time.time()-t0:.0f}s',round(run,3),flush=True)
    torch.save(net.state_dict(),out); C=ev(net); print(C); print('richtig',round(C.trace().item()/C.sum().item(),4))
