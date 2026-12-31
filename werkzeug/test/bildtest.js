// Stichprobe: laden die Bilder, die bei den neuen Karten eingetragen sind?
const fs=require('fs'); globalThis.window=globalThis; const R='/home/user/klausis-kartensammlung/';
for(const l of ['de','en','ja','ko','zh','tw','xx']) (0,eval)(fs.readFileSync(R+'katalog/'+l+'.js','utf8'));
const html=fs.readFileSync(R+'index.html','utf8'); const url=new Function(html.match(/const enc=.*\n/)[0]+html.match(/function url\([\s\S]*?\n}/)[0]+'return url')();
const u=new Set(); for(const l in KATALOG) for(const s of KATALOG[l]) for(const c of s.c) if(String(c[7]||'').startsWith('cm')&&c[2]) u.add(c[2]);
const a=[...u].sort(()=>Math.random()-.5).slice(0,700); let bad=[],n=0; const f=async()=>{ while(a.length){ const i=a.pop(); for(let k=0;;k++){ try{ const r=await fetch(url(i),{method:'GET',signal:AbortSignal.timeout(15000)}); r.body?.cancel(); if(!r.ok) bad.push([i,r.status]); break; }catch(e){ if(k>1){ bad.push([i,'x']); break; } } } n++; } };
Promise.all(Array.from({length:24},f)).then(()=>console.log('verschiedene Bilder',u.size,'geprüft',n,'fehlen',bad.length,bad.slice(0,20)));
