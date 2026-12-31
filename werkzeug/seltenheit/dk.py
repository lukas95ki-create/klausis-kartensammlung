import json
src=open('r2.py').read(); R='/home/user/klausis-kartensammlung/scan/'
import numpy as np
exec("def idx(l):"+src.split("def idx(l):")[1].split("ek,EV=")[0])
import subprocess
K=json.loads(subprocess.check_output(['node','-e',"globalThis.window=globalThis;const fs=require('fs');for(const l of ['en','ja'])(0,eval)(fs.readFileSync('"+R+"../katalog/'+l+'.js','utf8'));process.stdout.write(JSON.stringify(KATALOG))"]))
E={f"{s['id']}|{c[0]}":c[1] for s in K['en'] for c in s['c']}
ek,EV=idx('en'); jk,JV=idx('ja'); D={};bad=[]
for k,v in zip(jk,JV):
    if k.split('|')[0] in('BKB','BKR','BKW','BKZ','HXY','KK','XYA','XYB'):
        q=EV@v; j=q.argmax()
        if q[j]>.8: D[k]=[ek[j].split('|'),E[ek[j]]]
        else: bad.append((k,round(float(q[j]),2),E[ek[j]]))
json.dump(D,open('decks.json','w')); print(len(D),bad,[(k,v[1]) for k,v in D.items()][:16])
