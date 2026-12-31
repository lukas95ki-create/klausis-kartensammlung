import numpy as np
from PIL import Image
L=[l.split('\t') for l in open('lern.txt').read().split('\n')[:-1]]; X=np.memmap('lern.raw',np.uint8,'r').reshape(-1,400,288); L=L[:len(X)]
K=[i for i,l in enumerate(L) if l[0]=='ko' and l[4].startswith('86')]; J=[i for i,l in enumerate(L) if l[0]=='ja']
a=X[K[:1500]].astype(np.float32); print(len(K))
# Modell: I = B*(1-a)+255*a an festen Stellen. Aus lokaler Hochpass-Statistik schätzen
import cv2
hp=np.mean([x-cv2.GaussianBlur(x,(0,0),6) for x in a],0); hj=np.mean([x-cv2.GaussianBlur(x,(0,0),6) for x in X[J[:1500]].astype(np.float32)],0)
v=np.clip((hp)*8+128,0,255); w=np.clip(hj*8+128,0,255); Image.fromarray(np.hstack([v,w]).astype(np.uint8)).save('../neu/schau.png'); np.save('hp.npy',hp)
