"""Trägt Fingerabdrücke für neue Karten nach, ohne alles neu zu lernen: vorhandene bleiben, wie sie sind.
node werkzeug/1-bilder.js <ordner> && python3 werkzeug/3-nachtragen.py <ordner>   (braucht numpy und node, geht in Sekunden)"""
import sys,os,json,re,subprocess,numpy as np
src=sys.argv[1]; root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); NF=21*22+2*9*11
quelle=open(root+'/werkzeug/2-abdruecke.py',encoding='utf8').read(); ns={'np':np}
exec(quelle[quelle.index('def feat('):quelle.index('rng=')],ns); js=json.loads(re.search(r'^js=(".*")$',quelle,re.M)[1])
names=open(src+'/index.txt',encoding='utf8').read().split('\n')[:-1]; raw=np.memmap(src+'/bilder.raw',np.uint8,'r').reshape(-1,88,63,3); pos={n:i for i,n in enumerate(names)}
for l,sets in json.loads(subprocess.check_output(['node','-e',js,root])).items():
    b=open(f'{root}/scan/{l}.bin','rb').read(); n,D=np.frombuffer(b,np.int32,2); mean=np.frombuffer(b,np.float32,NF,8); M=np.frombuffer(b,np.float32,D*NF,8+4*NF).reshape(D,NF); V=np.frombuffer(b,np.int8,n*D,8+4*NF+4*D*NF).reshape(n,D)
    alt={k:i for i,k in enumerate((s,c) for s,cs in json.load(open(f'{root}/scan/{l}.json',encoding='utf8')) for c in cs.split('\n'))}; keys,rows,neu=[],[],0
    for s,cs in sets:
        ok=[]
        for k,u in cs:
            if (s,k) in alt: rows.append(V[alt[s,k]]); ok.append(k)
            elif u in pos: p=M@(ns['feat'](np.array(raw[pos[u]])[None])[0]-mean); rows.append(np.clip(np.round(p/np.linalg.norm(p)*127),-127,127).astype(np.int8)); ok.append(k); neu+=1
        if ok: keys.append([s,'\n'.join(ok)])
    print(l,'vorher',n,'jetzt',len(rows),'neu',neu)
    if neu or len(rows)!=n:
        open(f'{root}/scan/{l}.bin','wb').write(np.int32([len(rows),D]).tobytes()+mean.tobytes()+M.tobytes()+np.stack(rows).tobytes()); json.dump(keys,open(f'{root}/scan/{l}.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
