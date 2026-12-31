const fs=require('fs');global.window={};global.KATALOG=window.KATALOG={};const tot={};
for(const l of ['de','en','ja','ko','zh','tw']){eval(fs.readFileSync(`/home/user/klausis-kartensammlung/katalog/${l}.js`,'utf8'));let g=0,o=[];
 for(const s of KATALOG[l]){const by={};for(const c of s.c){const m=/^([A-Za-z]*)(\d+)[a-z]?$/.exec(c[0]);if(m)(by[m[1]]??=new Set()).add(+m[2]);}
  for(const p in by){const mx=Math.max(...by[p]);if(by[p].size<mx*.35)continue;const f=[];for(let i=1;i<=mx;i++)if(!by[p].has(i))f.push(p+i);if(f.length){g+=f.length;o.push(`${s.id} (${s.n.slice(0,26)}) ${f.length}/${mx}: ${f.slice(0,9).join(' ')}`);}}}
 console.log('==',l,'Lücken',g,'in',o.length,'Sets');console.log(o.sort((a,b)=>+b.match(/\) (\d+)\//)[1]-+a.match(/\) (\d+)\//)[1]).slice(0,l==='tw'||l==='ko'?14:18).join('\n'));}
