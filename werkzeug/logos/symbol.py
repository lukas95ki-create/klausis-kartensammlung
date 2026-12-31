import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
P='/root/.claude/uploads/6f8a2311-cced-56ab-a1eb-6e92607f5a58/1e792cd5-image.png'; T=130
i=Image.open(P).convert('RGB'); W,H=i.size; m=np.asarray(Image.open('icon/maske.png').convert('L')).astype(float)/255
m=np.clip((m-.35)/.4,0,1); k=m>.5; lab,n=nd.label(k); k=lab==1+np.argmax(nd.sum(k,lab,range(1,n+1))); k=nd.binary_closing(np.pad(k,30,mode='edge'),iterations=6)[30:-30,30:-30]; 
q=np.pad(k,((0,1),(1,1)),constant_values=True); q[0]=0; k=nd.binary_fill_holes(q)[:-1,1:-1]
m=np.maximum(np.where(nd.binary_erosion(k,iterations=2),1,0),np.where(nd.binary_dilation(k,iterations=1),m,0))
# Reste der grauen Wand zwischen Zacken und Haarsträhnen entfernen
z=np.asarray(i).astype(float); sat=z.max(-1)-z.min(-1); gr=(sat<34)&(z.min(-1)>78); gr=nd.binary_opening(gr,iterations=1); reg=np.zeros_like(gr); reg[0:60,588:735]=1; reg[0:150,240:535]=1; reg[60:260,130:330]=1; gr=nd.binary_dilation(gr&reg,iterations=2)&reg&(z.sum(-1)>110)
m=np.where(gr,0,m)
po=Image.new('L',(W,H),0); ImageDraw.Draw(po).polygon([(594,-2),(606,21),(615,28),(645,28),(690,13),(727,-2)],fill=255); m=np.where(np.asarray(po)>0,0,m)
# Leinwand oben erweitern und die im Original abgeschnittenen Kronenzacken fertig zeichnen (4fach groß, dann verkleinert)
R=4; ext=Image.new('RGBA',(W*R,(T+16)*R),(0,0,0,0)); d=ImageDraw.Draw(ext); p=lambda *q:[(x*R,(y+T)*R) for x,y in q]
def kurve(a,b,c,n=30): t=np.linspace(0,1,n)[:,None]; return [tuple(v) for v in (1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c)]
def zacke(li,re,z,linie=12):
    o=li+re[::-1]; d.polygon(p(*o),fill=(247,186,38)); 
    mid=[((a[0]*.45+b[0]*.55),(a[1]+b[1])/2) for a,b in zip(li,re)]; d.polygon(p(*(li+mid[::-1])),fill=(255,214,82))
    for l in(li,re): d.line(p(*l),fill=(10,8,8),width=linie*R,joint='curve'); [d.ellipse([(x-linie/2)*R,(y+T-linie/2)*R,(x+linie/2)*R,(y+T+linie/2)*R],fill=(10,8,8)) for x,y in l]
zacke(kurve((529,8),(549,-24),(569,-60)),kurve((594,8),(583,-22),(577,-60)),0)
zacke(kurve((722,8),(757,-12),(773,-56)),kurve((797,8),(788,-26),(783,-56)),0)
ext=ext.resize((W,T+16),Image.LANCZOS)
f=Image.new('RGBA',(W,H+T),(0,0,0,0)); a=i.convert('RGBA'); a.putalpha(Image.fromarray((m*255).astype('uint8'))); f.paste(a,(0,T))
e2=ext.crop((0,0,W,T+2)); f.alpha_composite(e2)
# Goldkugel von der rechten Zacke übernehmen
yy,xx=np.mgrid[0:100,0:100]; ku=i.crop((890,43,990,143)).convert('RGBA'); ku.putalpha(Image.fromarray((np.clip(36.5-np.hypot(xx-50.5,yy-51.5),0,1)*255).astype('uint8')))
for x,y in((573,-76),(779,-74)): f.alpha_composite(ku,(x-50,y+T-51))
f.save('icon/figur.png')
def symbol(S,scale,dy,bg,rand=9):
    N=1086; k=scale; w=round(W*k); g=f.resize((w,round(f.height*k)),Image.LANCZOS); c=Image.new('RGBA',(N,N),(0,0,0,0)); x=(N-w)//2; y=dy; ar=np.asarray(g); 
    if x>0: ar=np.concatenate([np.repeat(ar[:,2:3],x,1),ar,np.repeat(ar[:,-3:-2],N-w-x,1)],1); x=0
    g=Image.fromarray(ar); c.paste(g,(x,y),g); al=np.asarray(c)[...,3]
    ds=nd.distance_transform_edt(al<128); r=np.clip(rand+.5-ds,0,1); yy,xx=np.mgrid[0:N,0:N]; cx,cy=543,560; rr=np.hypot(xx-cx,yy-cy)/760
    A,B=[np.array(v,float) for v in bg]; b=A*(1-rr[...,None].clip(0,1))+B*rr[...,None].clip(0,1); st=(np.sin(np.arctan2(yy-cy,xx-cx)*14)*3).clip(-1,1); b=b+st[...,None]*7
    sh=nd.gaussian_filter(np.roll((ds<rand).astype(float),(16,0),(0,1)),16); b=b*(1-.45*sh[...,None]); b=b*(1-r[...,None])+np.array([248,247,243.])*r[...,None]
    o=Image.fromarray(b.clip(0,255).astype('uint8')).convert('RGBA'); o.alpha_composite(c); return o.convert('RGB').resize((S,S),Image.LANCZOS)
blau=((92,146,255),(24,62,170)); grau=((74,80,96),(16,17,21))
if __name__=='__main__':
    s=Image.new('RGB',(1140,790),(200,205,212)); X=10
    for c in(blau,grau):
        for sc,dy,mk in((1.,-22,'sq'),(.88,60,'ci')):
            t=symbol(270,sc,dy,c); 
            ma=Image.new('L',(1080,1080),0); D=ImageDraw.Draw(ma); D.rounded_rectangle([0,0,1079,1079],240,fill=255) if mk=='sq' else D.ellipse([0,0,1079,1079],fill=255); s.paste(t,(X,10),ma.resize((270,270))); u=t.resize((60,60),Image.LANCZOS); s.paste(u,(X+100,300),ma.resize((60,60))); X+=282
    v=f.convert('RGBA').crop((400,0,1086,400)); s.paste(v,(10,380),v); s.save('neu/schau.png')
