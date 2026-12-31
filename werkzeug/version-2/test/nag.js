const fs=require('fs'),X=require('/home/user/klausis-kartensammlung/scan.js'),N='/tmp/claude-0/s/866578010529/scratchpad/nag/';
const load=l=>{const keys=[];for(const[id,c]of JSON.parse(fs.readFileSync('scan/'+l+'.json')))for(const k of c.split('\n'))keys.push(l+'|'+id+'|'+k);const b=fs.readFileSync('scan/'+l+'.bin');return X.parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),keys)};
const im=(f,w,h)=>({width:w,height:h,data:fs.readFileSync(N+f)});const [sw,sh]=process.argv.slice(2).map(Number);
for(const l of ['de','ja','en','ko','zh','tw']){const ix=load(l),z=h=>h.slice(0,3).map(x=>ix.keys[x.i]+' '+x.s.toFixed(2)).join('  ');
 for(let i=0;i<4;i++){const q=X.match(ix,im('f'+i+'.raw',164,229),X.quick(82,114.5,126),1,2),a=X.match(ix,im('f'+i+'.raw',164,229),X.around(82,114.5,126));console.log(l,'rahmen',i,'auto',q[0].s.toFixed(2),'|',z(a),'| platz 208:',a.findIndex(x=>/SP\|208/.test(ix.keys[x.i])));}
 const t=Date.now(),h=X.match(ix,im('card.raw',211,300),X.anywhere(211,300),5);console.log(l,'zugeschnitten',z(h),Date.now()-t,'ms');const g=X.match(ix,im('shot.raw',sw,sh),X.anywhere(sw,sh),5);console.log(l,'ganzer Screenshot',z(g));}
