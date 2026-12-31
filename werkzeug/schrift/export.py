import torch,numpy as np,sys
d=torch.load(sys.argv[1]); o=[]
for k in ['a','b','d1','p1','d2','p2','d3','p3','d4','p4']:
    w=d[k+'.0.weight']; g=d[k+'.1.weight']/torch.sqrt(d[k+'.1.running_var']+1e-5); o+=[(w*g[:,None,None,None]).flatten(),d[k+'.1.bias']-d[k+'.1.running_mean']*g]
o+=[d['o.weight'].flatten(),d['o.bias']]; a=torch.cat(o).numpy().astype(np.float32); a.tofile(sys.argv[2]); print(len(a),a.nbytes)
