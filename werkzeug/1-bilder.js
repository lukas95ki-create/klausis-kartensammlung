// Lädt alle Kartenbilder, verkleinert sie auf 63×88 Punkte und legt sie in <ordner> ab.
// node werkzeug/1-bilder.js <ordner>   (braucht das Paket sharp, bricht nichts ab: erneut starten setzt fort)
const fs=require('fs'),path=require('path'),sharp=require('sharp'),{execFile}=require('child_process');
const out=process.argv[2], root=path.join(__dirname,'..'), SZ=63*88*3;
globalThis.window=globalThis; for(const f of fs.readdirSync(root+'/katalog')) if(/^(de|en|ja|ko|zh|tw)\.js$/.test(f)) (0,eval)(fs.readFileSync(root+'/katalog/'+f,'utf8'));
const html=fs.readFileSync(root+'/index.html','utf8');
const url=new Function(html.match(/const enc=.*\n/)[0]+html.match(/function url\([\s\S]*?\n}/)[0]+'return url')();
// Koreanische Trainerkarten sind anders nummeriert als japanische: nie das japanische Zweitbild nehmen
const pics=c=>[...new Set((c[2]?.[0]==='k'?[c[2]]:[c[2],c[6]]).filter(Boolean))];
// Ausgaben von Cardmarket (cm…) zählen nur mit eigenem Bild, sonst ist ihr Motiv schon da
const eigen=(c,reg)=>c[4]!=='bsp'&&(!String(c[7]||'').startsWith('cm')||!reg.has(c[2])), regulär=l=>new Set(KATALOG[l].flatMap(s=>s.c.filter(c=>c[4]!=='bsp'&&!String(c[7]||'').startsWith('cm')).map(c=>c[2])));
const jobs=new Map(); for(const l in KATALOG){ const reg=regulär(l); for(const s of KATALOG[l]) for(const c of s.c){ if(!eigen(c,reg)) continue; const p=pics(c); if(p.length&&!jobs.has(p[0])) jobs.set(p[0],p); } }
fs.mkdirSync(out,{recursive:true});
const done=new Set(), idx=out+'/index.txt', raw=out+'/bilder.raw';
if(fs.existsSync(idx)) for(const x of fs.readFileSync(idx,'utf8').split('\n')) if(x) done.add(x);
const byHost={}; for(const [k,p] of jobs) if(!done.has(k)) (byHost[k[0]]??=[]).push([k,p]);
const fi=fs.openSync(idx,'a'), fr=fs.openSync(raw,'a'), fe=fs.openSync(out+'/fehlt.txt','w');
let n=0,bad=0;
async function get(u){
  for(let i=0;i<3;i++){
    try{ const r=await fetch(u,{signal:AbortSignal.timeout(25000)}); if(r.status===404||r.status===403) return null; if(r.ok) return Buffer.from(await r.arrayBuffer()); }catch(e){}
    await new Promise(r=>setTimeout(r,800*(i+1)));
  }
  return null;
}
async function one([k,p]){
  for(const q of p){
    const b=await get(url(q)); if(!b) continue;
    try{
      const d=await sharp(b).flatten({background:'#888'}).resize(63,88,{fit:'fill'}).removeAlpha().toColourspace('srgb').raw().toBuffer();
      if(d.length!==SZ) continue;
      fs.writeSync(fr,d); fs.writeSync(fi,k+'\n'); n++; return;
    }catch(e){}
  }
  bad++; fs.writeSync(fe,k+'\n');
}
const work=(q,c)=>Array.from({length:c},async()=>{ while(q.length) await one(q.pop()); });
const t=setInterval(()=>console.log(n,'geladen',bad,'fehlen, offen',Object.entries(byHost).map(([h,q])=>h+':'+q.length).join(' ')),15000);
console.log('Bilder gesamt',jobs.size,'schon da',done.size);
Promise.all(Object.values(byHost).flatMap(q=>work(q,24))).then(()=>{ clearInterval(t); console.log('fertig',n,'fehlen',bad); });
