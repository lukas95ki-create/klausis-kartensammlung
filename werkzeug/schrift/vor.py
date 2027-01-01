# Lernbilder vorbereiten: Wasserzeichen heraus, nur Namenszeile und untere Hälfte (das Artwork verrät nichts über die Sprache)
import numpy as np,cv2,os
a=np.load('wz.npy'); k=(a>.4).astype(np.uint8); k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(k)
for i in range(1,n):
    if st[i,2]>45 or st[i,4]<12: k[lab==i]=0
a=a*cv2.dilate(k,np.ones((5,5),np.uint8)); a[a<.04]=0; np.save('wz2.npy',a)
L=open('l2.txt').read().split('\n')[:-1]; n=min(len(L),os.path.getsize('l2.raw')//115200); X=np.memmap('l2.raw',np.uint8,'r+',shape=(n,400,288)) if 0 else np.memmap('l2.raw',np.uint8,'r')[:n*115200].reshape(-1,400,288)
O=np.lib.format.open_memmap('l3.npy','w+',np.uint8,(n,400,288)); bad=0
for i in range(n):
    x=X[i]
    if L[i].startswith('ko'):
        big=L[i].split('\t')[4].startswith('86')
        x=((x-255*a)/(1-a)).clip(0,255).astype(np.uint8) if big else x
    O[i]=x
open('l3.txt','w').write('\n'.join(L[:n])+'\n'); print(n)
j=[i for i in range(n) if L[i].startswith('ko')][10:400:65]; cv2.imwrite('../neu/schau.png',np.hstack([O[q] for q in j]))
