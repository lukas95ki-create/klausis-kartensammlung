# Nach r3.py: Seltenheiten der neuen Sets (n3.py) und Lücken in japanischen Sets (Bulbapedia) ergänzen
import json,re,subprocess,collections as C
R='/home/user/klausis-kartensammlung/'
exec([x for x in open('r2.py').read().split('\n') if x.startswith('M={')][0])
M|={'Rare Holo LV.X':'LVX','Rare Prime':'PRI','Rare Holo Prime':'PRI','SuperRare Holo':'PRI','LEGEND':'LEG','Rare Holo LEGEND':'LEG','Rare Holo Star':'ST','ShinyRare Holo':'S','Rare Holo ex':'RR','Holo Rare LV.X':'LVX','Common Holo':'C','Uncommon Holo':'U','Ultra-Rare Rare':'RR','Rare PRIME':'PRI','Rare Holo LV. X':'LVX','Double Rare ':'RR','C':'C','U':'U','R':'R','RR':'RR','RRR':'RRR','SR':'SR','UR':'UR','HR':'HR','AR':'AR','SAR':'SAR','S':'S','SSR':'SSR','CHR':'CHR','CSR':'CSR','K':'K','A':'A','ACE':'ACE','PR':'PS','TR':'R','MUR':'MUR','BWR':'BWR','MA':'MA'}
d=json.loads(subprocess.check_output(['node','-e',"globalThis.window=globalThis;const fs=require('fs');for(const l of ['de','en','ja','ko','tw'])for(const o of ['katalog','selten'])(0,eval)(fs.readFileSync('"+R+"'+o+'/'+l+'.js','utf8'));process.stdout.write(JSON.stringify([KATALOG,SELTEN]))"]))
K,Q=d; P,W,A,_=json.load(open('r.json')); J=json.load(open('jrar.json')); un=C.Counter()
src=open('n3.py').read(); exec("def pid"+open('r1.py').read().split("def pid")[1].split("for l in K:")[0]); _pid=pid
exec([x for x in src.split('\n') if x.startswith('def pid(s)')][0]); exec([x for x in src.split('\n') if x.startswith('st=')][0])
def m(r):
    if not r or r in('None','-'): return
    if r not in M: un[r]+=1
    return M.get(r)
# Bulbapedia-Listen für Sets, die schon im Katalog waren
from n1 import B as BB
BL={i:{st(c[0].split('/')[0]):c[2] for c in l} for (j,e),(i,l,s) in BB.items() if i and l and l[0][0]!='None'}
for l in('de','en','ja'):
    x={s:{n:r for r,v in q.items() for n in v.split(',')} for s,q in Q[l].items()}; a=sum(map(len,x.values()))
    p={i:{st(k):v for k,v in P[i].items()} for i in P}; w={i:{st(k):v for k,v in W[i].items()} for i in W}
    for s in K[l]:
        o=x.setdefault(s['id'],{})
        for c in s['c']:
            k=c[7] if len(c)>7 and c[7] else c[0]
            if k in o: continue
            r=None
            if l=='ja': r=m(J.get(s['id'],{}).get(k)) or m(BL.get(s['id'],{}).get(st(c[0]))) or ('PR' if s['s']=='Promos & Boxen' and s['id']!='JP-GENGAR' else None)
            else:
                for i in pid(s['id']): r=r or m(p[i].get(st(c[0])))
                r=r or m(w.get(s['id'],{}).get(st(c[0])))
                if s['id'] in('ex5.5',): r=r
            if r: o[k]=r
    out={}
    for s,v in x.items():
        for n,r in v.items(): out.setdefault(s,{}).setdefault(r,[]).append(n)
    open(R+f'selten/{l}.js','w').write("window.SELTEN=window.SELTEN||{};SELTEN."+l+"="+json.dumps({s:{r:','.join(v) for r,v in q.items()} for s,q in out.items()},ensure_ascii=False,separators=(',',':'))+";\n")
    print(l,a,'->',sum(map(len,x.values())),'von',sum(len(s['c']) for s in K[l]))
print(un)
