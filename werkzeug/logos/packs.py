import json,re,os,subprocess
from PIL import Image
R='/home/user/klausis-kartensammlung/'
ja={k:(v,0) for k,v in json.load(open('map_auto.json')).items()}
ja.update({k:(v,0) for k,v in dict(M7=0,M6a=2,S8a=48,XY=98,CP5=105,XY11b=106,XY11r=107,CP4=108,DP1a=158,DP1b=159,ADV1=173,E1=178,PMCG1=188).items()}); ja.pop('MF',None)
K="""M7 M6a M6 M5 M4 M3 M2a M2 M1L M1S SV11B SV11W SV10 SV9a SV9 SV8a SV8 SV7a SV7 SV6a SV6 SV5a SV5K SV5M SV4a SV4K SV4M SV3a SV3 SV2a SV2P SV2D SV1a SV1S SV1V S12a S12 S11a S11 S10a S10b S10D S10P S9a S9 S8b S8 S8a S7D S7R S6a S6H S6K S5a S5I S5R S4a S4 S3a S3 S2a S2 S1a - SM12a SM12 SM11b SM11a SM8b SM11 SM10b SM10a SM10 SMP2 SM9b SM9a - SM9 SM8a SM7a - SM8 SM7b SM7 SM6b SM6a SM6 SM5p SM5S/SM5M SM4p SM3p SM4S/SM4A XY SM3H/SM3N SM2p SM2L/SM2K SM1p SM1S/SM1M - - CP5 XY11b/XY11r - CP4 CP3 XY10 XY9 CP2 XY8a/XY8b XY7 XY6 CP1 XY5a/XY5b XY4 XY3 XY2 XY1a/XY1b EBB BW9 SC BW8a/BW8b BW1a/BW1b BW2 BW3a/BW3b BW4 DS BW5a/BW5b BW6a/BW6b BW7""".split()
assert len(K)==129
ko={}
for i,k in enumerate(K):
    if k!='-':
        for j,x in enumerate(k.split('/')): ko[x]=(i,j)
if __name__=='__main__':
    S=json.loads(subprocess.check_output(['node','-e',"globalThis.window=globalThis;const fs=require('fs');for(const l of ['ja','ko'])(0,eval)(fs.readFileSync('"+R+"katalog/'+l+'.js','utf8'));console.log(JSON.stringify(['ja','ko'].map(l=>KATALOG[l].map(s=>[s.id,s.n,s.o||'',s.c.length]))))"]))
    kr=json.load(open('kr.json')); pr=json.load(open('prod.json')); os.makedirs('out',exist_ok=True); n=0;sz=0
    for l,m,src,T in(('ja',ja,'pk',[re.sub('<[^>]*>','',p['productTitle']) for p in pr]),('ko',ko,'kr',[k[1] for k in kr])):
        ids={s[0]:s for s in S[0 if l=='ja' else 1]}
        print(l,len(m),'nicht im Katalog:',[k for k in m if k not in ids],'große ohne Packung:',[k for k,s in ids.items() if k not in m and s[3]>=60])
        for k,(i,j) in m.items():
            if k not in ids: continue
            im=Image.open(f'cut/{src}_{i}_{j}.png'); h=250; 
            if im.height>h: im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
            p=f'out/{l}_{k}.webp'; im.save(p,quality=80,method=6); n+=1; sz+=os.path.getsize(p)
            print(f'{k}={ids[k][1][:26]}<{T[i][:44]}>',end=' ; ')
        print()
    print(n,sz//1024,'KB')
