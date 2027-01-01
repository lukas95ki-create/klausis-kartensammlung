// Lernbilder: je Sprache zufällig über alle Sets verteilt, nur echte Bilder dieser Sprache. Graustufen 288×400
const fs=require('fs'),sharp=require('sharp');const R='/home/user/klausis-kartensammlung/';
globalThis.window=globalThis;for(const l of ['de','en','ja','ko','zh','tw'])(0,eval)(fs.readFileSync(R+'katalog/'+l+'.js','utf8'));
const html=fs.readFileSync(R+'index.html','utf8');const url=new Function(html.match(/const enc=.*\n/)[0]+html.match(/function url\([\s\S]*?\n}/)[0]+'return url')();
let sd=7;const rnd=()=>{sd=(sd*1103515245+12345)&0x7fffffff;return sd/0x7fffffff};const mix=a=>{for(let i=a.length-1;i>0;i--){const j=rnd()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const TEST=new Set(['de','en','ja','ko','zh','tw'].flatMap(l=>JSON.parse(fs.readFileSync('t_'+l+'.man'))));
const W=288,H=400,N=+process.argv[2]||1700;const jobs=[];
for(const l in KATALOG){const q=KATALOG[l].map(s=>mix(s.c.filter(c=>c[2]&&!c[4]&&!String(c[7]||'').startsWith('cm')).map(c=>[l,s.id,String(c[7]||c[0]),c[2]]).filter(j=>!TEST.has(j.slice(0,3).join('|'))))).filter(x=>x.length);const o=[];for(let i=0;o.length<N&&q.some(x=>x.length>i);i++)for(const x of mix([...q]))if(x[i]&&o.length<N)o.push(x[i]);jobs.push(...o);}
const by={};for(const j of mix(jobs))(by[j[3][0]]??=[]).push(j);console.log(Object.entries(by).map(([k,v])=>k+':'+v.length).join(' '));
const fd=fs.openSync('l2.raw','w'),fi=fs.openSync('l2.txt','w');let n=0,bad=0,by_=0;
async function one(j){try{const r=await fetch(url(j[3],1),{signal:AbortSignal.timeout(30000)});if(!r.ok)throw r.status;const b=Buffer.from(await r.arrayBuffer());by_+=b.length;const m=await sharp(b).metadata();if(m.width>m.height)throw 'quer';const d=await sharp(b).flatten({background:'#888'}).resize(W,H,{fit:'fill'}).greyscale().raw().toBuffer();if(d.length!==W*H)throw 'len';fs.writeSync(fd,d);fs.writeSync(fi,j.join('\t')+'\t'+m.width+'x'+m.height+'\n');n++}catch(e){bad++}}
const t=setInterval(()=>console.log(n,bad,(by_/1e6|0)+'MB'),20000);
Promise.all(Object.values(by).flatMap(q=>Array.from({length:12},async()=>{while(q.length)await one(q.pop())}))).then(()=>{clearInterval(t);console.log('fertig',n,bad,(by_/1e6|0)+'MB')});
