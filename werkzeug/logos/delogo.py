import os,json,re,numpy as np
from PIL import Image
from scipy import ndimage as nd
K="30th bw1 bw10 bw3 bw4 bw5 bw6 bw7 bw8 bw9 col1 dp7 ex1 ex10 ex3 hgss2 hgss3 hgss4 me05 me06 mep neo2 g1 sm10 sm11 sm12 sm3 sm5 sm6 sm7 sm8 sm9 sv10.5b sv10.5w xy10 xy11 xy12 xy2 xy4 xy5 xy6 xy7 xy8 xy9".split()
R='/home/user/klausis-kartensammlung/'; tot=0
for k in K:
    i=Image.open('de/de_'+k); a=np.asarray(i.convert('RGBA')).astype(float).copy()
    if a[...,3].min()>200:
        i=i.convert('RGB'); 
        if i.width>1200: i=i.resize((1200,round(i.height*1200/i.width)),Image.LANCZOS)
        a=np.asarray(i.convert('RGBA')).astype(float).copy(); mn=a[...,:3].min(-1); near=np.pad(mn>232,1,constant_values=True); lab,n=nd.label(near); bg=(lab==lab[0,0])[1:-1,1:-1]
        rand=nd.binary_dilation(bg,iterations=2)&~bg; al=np.where(bg,0,255.); d=np.clip((255-mn)/110,0,1); al[rand]=d[rand]*255
        # Weiß aus den Randpixeln herausrechnen
        f=np.maximum(al[...,None]/255,.05); c=np.clip((a[...,:3]-255*(1-f))/f,0,255); a[...,:3]=np.where(rand[...,None],c,a[...,:3]); a[...,3]=al
    m=Image.fromarray(a.astype('uint8'),'RGBA'); m=m.crop(m.getchannel('A').point(lambda v:255*(v>12)).getbbox()); m.thumbnail((400,220),Image.LANCZOS)
    p=R+f'logos/de_{k}.webp'; m.save(p,quality=88,method=6); tot+=os.path.getsize(p)
print(len(K),tot//1024,'KB')
p=R+'katalog/logos.js'; s=open(p,encoding='utf8').read(); i=s.index('{'); j=s.rindex('}')+1; d=json.loads(s[i:j])
for k in K: d['de'][k]=f'logos/de_{k}.webp'
d['en']['mep']='logos/de_mep.webp'
open(p,'w',encoding='utf8').write(s[:i]+json.dumps(d,ensure_ascii=False,separators=(',',':'))+s[j:])
W=Image.new('RGB',(8*200,6*110),(16,17,21))
for n,k in enumerate(K):
    t=Image.open(R+f'logos/de_{k}.webp').convert('RGBA'); t.thumbnail((190,100)); W.paste(t,((n%8)*200+5,(n//8)*110+5),t)
W.save('../neu/schau.png')
