const fs=require('fs'),S='/tmp/claude-0/s/866578010529/scratchpad/';const X=require('/home/user/klausis-kartensammlung/scan.js');const l=process.argv[2];
const keys=[];for(const[id,c]of JSON.parse(fs.readFileSync('scan/'+l+'.json')))for(const k of c.split('\n'))keys.push(l+'|'+id+'|'+k);
const b=fs.readFileSync('scan/'+l+'.bin');const ix=X.parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),keys);
const r=fs.readFileSync(S+'t/'+l+'.raw'),man=JSON.parse(fs.readFileSync(S+'t/'+l+'.man'));let p=0;const st={auto:[0,0,0,0,0,0],knopf:[0,0,0,0,0,0],foto:[0,0,0,0,0,0]};
for(let i=0;i<man.length;i++){const A={width:164,height:229,data:r.subarray(p,p+=164*229*4)},B={width:225,height:300,data:r.subarray(p,p+=225*300*4)};if(!keys.includes(man[i]))continue;
 for(const n in st){if(n==='foto'&&i%4)continue;const s=st[n],t=Date.now();const h=n==='auto'?X.match(ix,A,X.quick(82,114.5,126),1,2):n==='knopf'?X.match(ix,A,X.around(82,114.5,126)):X.match(ix,B,X.anywhere(225,300),5);s[4]+=Date.now()-t;s[0]++;
 const j=h.findIndex(x=>keys[x.i]===man[i]),tw=j>=0&&h[j].s>=h[0].s-.04;if(j===0)s[1]++;if(tw)s[2]++;if(j>=0)s[3]++;if(n==='auto'&&h[0].s>=.84&&!tw)s[5]++;}}
for(const n in st){const s=st[n];console.log(l,n,`Platz1 ${s[1]}/${s[0]}, inkl. gleiches Motiv ${s[2]}, in Auswahl ${s[3]}, ${s[4]/s[0]|0} ms`+(n==='auto'?`, falscher Alarm ${s[5]}`:''))}
