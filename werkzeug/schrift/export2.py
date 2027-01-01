# Gewichte als Int8 je Kanal: für jede Schicht [Maß je Ausgang f32][Versatz f32][Matrix int8]. Kopf entfällt, Aufbau steht in scan.js
import torch,numpy as np,sys
d=torch.load(sys.argv[1]); f=[];q=[]
for k in 'abdefg':
    w=d[k+'.0.weight']; g=d[k+'.1.weight']/torch.sqrt(d[k+'.1.running_var']+1e-5); f.append((w*g[:,None,None,None],d[k+'.1.bias']-d[k+'.1.running_mean']*g))
f.append((d['o.weight'],d['o.bias'])); A=[];B=[]
for w,b in f:
    w=w.flatten(1).numpy(); m=np.abs(w).max(1)/127+1e-12; A+=[m,b.numpy()]; B.append(np.round(w/m[:,None]).astype(np.int8).ravel())
open(sys.argv[2],'wb').write(np.concatenate(A).astype(np.float32).tobytes()+np.concatenate(B).tobytes()); print(sum(len(a) for a in A),sum(len(b) for b in B))
