// Alle Sprachen zugleich: wird die richtige Karte in der richtigen Sprache gefunden, egal welche Sprache zuerst dran ist?
const fs=require('fs'),S='/tmp/claude-0/s/866578010529/scratchpad/',R='/home/user/klausis-kartensammlung/';const X=require(R+'scan.js');
const l=process.argv[2],first=process.argv[3]||'de',step=+process.argv[4]||1;const LG=['de','en','ja','ko','zh','tw'],I={};
for(const g of LG){const keys=[];for(const[id,c]of JSON.parse(fs.readFileSync(R+'scan/'+g+'.json')))for(const k of c.split('\n'))keys.push(g+'|'+id+'|'+k);const b=fs.readFileSync(R+'scan/'+g+'.bin');I[g]=X.parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),keys);I[g].l=g;}
console.log('schnell',!!I.de.w);const r=fs.readFileSync(S+'t/'+l+'.raw'),man=JSON.parse(fs.readFileSync(S+'t/'+l+'.man'));let p=0,n=0,a=0,tw=0,lang=0,inl=0,live=0,falsch=0,ms=0,ms2=0;const bad=[];
for(let i=0;i<man.length;i++){const A={width:164,height:229,data:r.subarray(p,p+=164*229*4)};p+=225*300*4;if(!I[l].keys.includes(man[i])||i%step)continue;n++;
 let t=performance.now();let best=null;for(const g of [first,...LG.filter(x=>x!==first)]){const h=X.match(I[g],A,X.quick(82,114.5,126),1,2);if(!best||h[0].s>best[0].s)best=h;if(g===first&&h[0].s>=.84)break;}ms+=performance.now()-t;
 if(best[0].s>=.84)live++;t=performance.now();const g0=best[0].l,h0=X.match(I[g0],A,X.around(82,114.5,126)),h=X.merge(h0,LG.filter(g=>g!==g0).map(g=>I[g]),A);ms2+=performance.now()-t;
 const j=h.findIndex(x=>x.k===man[i]);if(j===0)a++;if(j>=0&&h[j].s>=h[0].s-.05)tw++;if(j>=0)inl++;if(h[0].l===l)lang++;else bad.push(man[i]+' -> '+h[0].k+' '+h[0].s.toFixed(2)+' / '+(j<0?'-':h[j].s.toFixed(2)));if(best[0].s>=.84&&(j<0||h[j].s<h[0].s-.05))falsch++;}
console.log(l,'zuerst',first,`Karten ${n}, Platz1 ${a}, inkl. gleiches Motiv ${tw}, in Auswahl ${inl}, Sprache richtig ${lang}, automatisch ${live}, falsch ${falsch}, ${ms/n|0} + ${ms2/n|0} ms`);console.log(bad.slice(0,6).join('\n'));
