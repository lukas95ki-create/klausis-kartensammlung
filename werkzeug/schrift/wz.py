# Wasserzeichen der koreanischen Bilder: Deckung je Punkt schätzen, Probe zum Entfernen
import numpy as np,cv2
L=[l.split('\t') for l in open('l2.txt').read().split('\n')[:-1]]; n=min(len(L),__import__('os').path.getsize('l2.raw')//115200); X=np.memmap('l2.raw',np.uint8,'r')[:n*115200].reshape(-1,400,288)
i=[k for k in range(n) if L[k][0]=='ko' and L[k][4].startswith('86')][:3500]; o=[k for k in range(n) if L[k][0]!='ko'][:3500]; print(len(i))
A=np.array(X[i],np.float32); m=A.mean(0)
yy,xx=np.mgrid[0:400,0:288]; band=np.abs(yy-(248-.40*xx))
# glatter Untergrund: Mittel neben dem Streifen hindurch, robust mit breitem Median der unbedeckten Punkte
base=m.copy(); 
for _ in range(4):
    g=cv2.morphologyEx(base,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); base=np.minimum(base,cv2.GaussianBlur(g,(0,0),4)+1.5)
a=(m-base)/(255-base); a[(band>34)]=0; a=np.clip(a,0,1); print('Deckung max',a.max(),np.percentile(a[band<26],[50,75,90,97])); np.save('wz.npy',a.astype(np.float32))
t=[]
for k in i[5:400:80]:
    x=X[k].astype(np.float32); y=(x-255*a)/(1-a); t.append(np.hstack([x,np.clip(y,0,255)]))
cv2.imwrite('../neu/schau.png',np.vstack([np.hstack(t[:3]),np.hstack([np.hstack([a*600,m])]+t[3:5])]).clip(0,255)[:, :1728])
