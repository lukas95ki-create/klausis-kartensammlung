import sys,os,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
def frei(p):
    i=Image.open(p); a=np.asarray(i.convert('RGBA')).astype(int)
    if (a[...,3]<20).mean()>.05: fg=a[...,3]>60; soft=a[...,3]/255
    else:
        rgb=a[...,:3]; c=np.median(np.concatenate([rgb[0],rgb[-1],rgb[:,0],rgb[:,-1]]),0)
        near=(abs(rgb-c).max(-1)<14); lab,n=nd.label(near)
        rand=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
        bg=np.isin(lab,list(rand)); fg=nd.binary_opening(~bg,iterations=2); fg=nd.binary_fill_holes(fg); soft=None
    lab,n=nd.label(nd.binary_closing(np.pad(fg,8),iterations=3)[8:-8,8:-8]); sz=nd.sum(fg,lab,range(1,n+1)); out=[]
    for k in np.argsort(-np.array(sz)):
        if sz[k]<.25*max(sz): continue
        s=nd.find_objects(lab)[k]; m=(lab[s]==k+1)
        al=(m*255).astype('uint8') if soft is None else (soft[s]*m*255).astype('uint8')
        im=np.dstack([a[s][...,:3].astype('uint8'),al]); out.append((s[1].start,Image.fromarray(im,'RGBA')))
    return [x for _,x in sorted(out,key=lambda t:t[0])]
