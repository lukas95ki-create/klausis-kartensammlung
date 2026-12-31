import json,re,glob,os,io,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as TP
exec(open('gfind.py').read().split("for l in K:\n    x=")[0].replace("print","0 and print"))
R='/home/user/klausis-kartensammlung/'
import subprocess
K=json.loads(subprocess.check_output(['node','-e',"globalThis.window=globalThis;const fs=require('fs');for(const l of ['de','en','ja','ko','zh','tw','xx']){(0,eval)(fs.readFileSync('"+R+"katalog/'+l+'.js','utf8'));(0,eval)(fs.readFileSync('"+R+"selten/'+l+'.js','utf8'))};process.stdout.write(JSON.stringify([KATALOG,SELTEN]))"])); K,SEL=K
rar={l:{f'{s}|{n}':r for s,d in SEL[l].items() for r,x in d.items() for n in x.split(',')} for l in K}
zh=set('CSV5C|18587 CSV5C|18588 CSV5C|18589 151C-Gathering|12294 151C-Gathering|12295 151C-Gathering|12296 151C-Hope|12294 151C-Hope|12295 151C-Hope|12296 151C-Journey|12294 151C-Journey|12295 151C-Journey|12296 151C-Surprise|12294 151C-Surprise|12295 151C-Surprise|12296 CS5.5C|3399 CS4bC|4794 CS4bC|4795 collect-151-dream-figure-promo|21479 cs-u-promo-pack|14367 CS3aC|6017 CSM2bC|10464 CSM2bC|10488 CSM2bC|10701 CSM2bC|10702'.split())
G={l:[] for l in K}
for l in K:
    for s in K[l]:
        cs=[]
        for c in s['c']:
            k=f"{s['id']}|{c[7] if len(c)>7 and c[7] else c[0]}"
            if pat.search(' '.join(map(str,[c[1],c[3] if len(c)>3 else '',c[2] or '']))) or (l=='zh' and k in zh):
                c=[*c]+['']*(8-len(c)); c[1]=c[1] or 'Gengar'; cs.append(c[:8]+[rar[l].get(k,'')])
        if cs: G[l].append({**{a:b for a,b in s.items() if a!='c'},'c':cs})
for l in G: print(l,sum(len(s['c']) for s in G[l]),'ohne Bild',sum(not c[2] for s in G[l] for c in s['c']),[(s['id'],c[0],c[1]) for s in G[l] for c in s['c']] if l in('de','ja') else '')
open(R+'katalog/gengar.js','w',encoding='utf8').write('// Gengar-Jagd: alle Gengar-Karten. Je Karte an 9. Stelle die Seltenheit. Erzeugt mit werkzeug/seltenheit/gengar.py\nwindow.GENGAR='+json.dumps(G,ensure_ascii=False,separators=(',',':')).replace('{"id"','\n{"id"')+';\n')
