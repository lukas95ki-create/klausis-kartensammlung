const fs=require('fs');global.window={};
const K={};for(const l of ['ja','ko','zh','tw','en','de']){global.KATALOG=window.KATALOG=window.KATALOG||{};eval(fs.readFileSync(`/home/user/klausis-kartensammlung/katalog/${l}.js`,'utf8'));K[l]=window.KATALOG[l];}
for(const l of ['ja','ko','zh','tw']) for(const s of K[l]) if(/promo|-P$|プロモ|프로모/i.test(s.id+s.n+(s.o||''))){
 const nr=s.c.map(c=>parseInt(c[0])).filter(x=>x>0),mx=Math.max(0,...nr),set=new Set(nr);let gap=0;for(let i=1;i<=mx;i++)if(!set.has(i))gap++;
 console.log(l,s.id,'|',s.n,'|',s.d,'| karten',s.c.length,'max',mx,'lücken',gap,'ohne bild',s.c.filter(c=>!c[2]&&!c[6]).length);}
const sp=K.ja.find(s=>s.id==='S-P');if(sp)console.log(JSON.stringify(sp.c.filter(c=>+c[0]>200&&+c[0]<215)));
for(const l of ['ja','ko','zh','tw'])for(const s of K[l])for(const c of s.c)if(+c[0]===208&&/ピカチュウ|Pikachu|피카츄|皮卡丘/.test(c[1]+c[3]))console.log('208',l,s.id,JSON.stringify(c));
