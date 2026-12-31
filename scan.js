// Kartenscanner. Vergleicht das Kamerabild auf dem Gerät mit Fingerabdrücken aller Kartenbilder, in allen Sprachen zugleich.
// Fotos verlassen das Gerät nicht. Fingerabdrücke: scan/<sprache>.bin, erzeugt mit werkzeug/.
{
/* ---------- Merkmale: Karte auf 63×88 Punkte, Helligkeit 21×22, Farbe 9×11 ---------- */
const CW=63,CH=88,NF=21*22+2*9*11;
function feat(rgb,out=new Float32Array(NF)){
  out.fill(0);
  for(let y=0,i=0;y<CH;y++) for(let x=0;x<CW;x++,i+=3){
    const r=rgb[i],g=rgb[i+1],b=rgb[i+2], Y=.299*r+.587*g+.114*b, c=462+(y>>3)*9+(x/7|0);
    out[(y>>2)*21+(x/3|0)]+=Y/12; out[c]+=(b-Y)/56; out[c+99]+=(r-Y)/56;
  }
  let m=0,s=0; for(let i=0;i<462;i++) m+=out[i]; m/=462;
  for(let i=0;i<462;i++){ out[i]-=m; s+=out[i]*out[i]; } s=Math.sqrt(s/462)+4;
  for(let i=0;i<462;i++) out[i]/=s;
  for(let k=462;k<NF;k+=99){ let q=0; for(let i=0;i<99;i++) q+=out[k+i]; q/=99; for(let i=0;i<99;i++) out[k+i]=(out[k+i]-q)/s; }
  return out;
}
// Karte aus dem Bild tasten: Mitte, Breite in Punkten, Drehung im Bogenmaß
function sample(im,cx,cy,w,rot,out){
  const {data:d,width:W,height:H}=im, k=w/CW, c=Math.cos(rot)*k, s=Math.sin(rot)*k;
  for(let y=0,o=0;y<CH;y++) for(let x=0;x<CW;x++,o+=3){
    const u=x-31, v=y-43.5; let X=cx+u*c-v*s, Y=cy+u*s+v*c;
    X=X<0?0:X>W-1.01?W-1.01:X; Y=Y<0?0:Y>H-1.01?H-1.01:Y;
    const x0=X|0,y0=Y|0,fx=X-x0,fy=Y-y0,p=(y0*W+x0)*4,q=p+W*4,a=(1-fx)*(1-fy),b=fx*(1-fy),e=(1-fx)*fy,f=fx*fy;
    out[o]=d[p]*a+d[p+4]*b+d[q]*e+d[q+4]*f;
    out[o+1]=d[p+1]*a+d[p+5]*b+d[q+1]*e+d[q+5]*f;
    out[o+2]=d[p+2]*a+d[p+6]*b+d[q+2]*e+d[q+6]*f;
  }
  return out;
}
// Datei: Int32 Anzahl, Int32 Maße D, Float32 Mittel[NF], Float32 Matrix[D×NF], Int8 Abdrücke[n×D]
// Schneller Rechenkern (WebAssembly mit SIMD, Quelle: werkzeug/rechenkern.js). Kann das Gerät ihn nicht, rechnet JavaScript.
const KERN='AGFzbQEAAAABCAFgBH9/f38AAggBAW0BbQIAAQMCAQAHBQEBZgAACt4CAdsCAQF7A0D9DAAAAAAAAAAAAAAAAAAAAAAhBCAEIAD9AQMAIAL9AAQA/boB/a4BIQQgBCAA/QEDCCAC/QAEEP26Af2uASEEIAQgAP0BAxAgAv0ABCD9ugH9rgEhBCAEIAD9AQMYIAL9AAQw/boB/a4BIQQgBCAA/QEDICAC/QAEQP26Af2uASEEIAQgAP0BAyggAv0ABFD9ugH9rgEhBCAEIAD9AQMwIAL9AARg/boB/a4BIQQgBCAA/QEDOCAC/QAEcP26Af2uASEEIAQgAP0BA0AgAv0ABIAB/boB/a4BIQQgBCAA/QEDSCAC/QAEkAH9ugH9rgEhBCAEIAD9AQNQIAL9AASgAf26Af2uASEEIAQgAP0BA1ggAv0ABLAB/boB/a4BIQQgAyAE/RsAIAT9GwFqIAT9GwIgBP0bA2pqNgIAIABB4ABqIQAgA0EEaiEDIAFBAWsiAQ0ACws=';
let mod; try{ mod=new WebAssembly.Module(Uint8Array.from(atob(KERN),c=>c.charCodeAt(0))); }catch(e){ mod=null; }
function fast(V,n,D){
  if(!mod||D!==96) return null;
  try{
    const v=n*96, q=(v+15)&~15, o=q+192, mem=new WebAssembly.Memory({initial:Math.ceil((o+n*4)/65536)});
    new Int8Array(mem.buffer,0,v).set(V);
    return {f:new WebAssembly.Instance(mod,{m:{m:mem}}).exports.f,q,o,Q:new Int16Array(mem.buffer,q,96),O:new Int32Array(mem.buffer,o,n)};
  }catch(e){ return null; }
}
function parse(buf,keys){
  const h=new Int32Array(buf,0,2), n=h[0], D=h[1];
  const V=new Int8Array(buf,8+NF*4+D*NF*4,n*D);
  return {n,D,mean:new Float32Array(buf,8,NF),M:new Float32Array(buf,8+NF*4,D*NF),V,w:fast(V,n,D),keys};
}
function project(ix,f){
  const {D,M,mean}=ix, o=new Float32Array(D); let s=0;
  for(let j=0,k=0;j<D;j++){ let a=0; for(let i=0;i<NF;i++) a+=M[k++]*(f[i]-mean[i]); o[j]=a; s+=a*a; }
  s=1/Math.sqrt(s||1); for(let j=0;j<D;j++) o[j]*=s;
  return o;
}
function scores(ix,q,best){
  const {n,D,V,w}=ix; let top=-1;
  if(w){
    for(let j=0;j<96;j++) w.Q[j]=q[j]*16384; w.f(0,n,w.q,w.o);
    for(let i=0,O=w.O;i<n;i++){ const a=O[i]/2080768; if(a>best[i]) best[i]=a; if(a>top) top=a; } // 16384*127
    return top;
  }
  for(let i=0,k=0;i<n;i++){ let a=0; for(let j=0;j<D;j++) a+=V[k++]*q[j]; a/=127; if(a>best[i]) best[i]=a; if(a>top) top=a; }
  return top;
}
// guess: vermutete Lagen [cx,cy,w,rot]. Erst grob alle prüfen, dann von den besten aus nachziehen.
function match(ix,im,guess,refine=2,rounds=4){
  const best=new Float32Array(ix.n).fill(-1), px=new Float32Array(CW*CH*3), f=new Float32Array(NF);
  const tryAt=g=>scores(ix,project(ix,feat(sample(im,g[0],g[1],g[2],g[3],px),f)),best);
  let l=guess.map(g=>[tryAt(g),g]).sort((a,b)=>b[0]-a[0]).slice(0,refine);
  for(let r=0,st=1;r<rounds;r++,st*=.6) l=l.map(([s,g])=>{
    for(const d of [[.05,0,0,0],[-.05,0,0,0],[0,.05,0,0],[0,-.05,0,0],[0,0,.06,0],[0,0,-.06,0],[0,0,0,.05],[0,0,0,-.05]]){
      const h=[g[0]+d[0]*g[2]*st,g[1]+d[1]*g[2]*st,g[2]*(1+d[2]*st),g[3]+d[3]*st], t=tryAt(h);
      if(t>s){ s=t; g=h; }
    }
    return [s,g];
  });
  const idx=[...best.keys()].sort((a,b)=>best[b]-best[a]).slice(0,24);
  const h=idx.map(i=>({i,s:best[i],l:ix.l,k:ix.keys[i]})); h.pose=l.sort((a,b)=>b[0]-a[0])[0][1]; return h;
}
const around=(cx,cy,w)=>{ const o=[]; for(const s of [.9,1,1.1]) for(const x of [-.07,0,.07]) for(const y of [-.08,0,.08]) o.push([cx+x*w,cy+y*w,w*s,0]); return o; };
const quick=(cx,cy,w)=>{ const o=[]; for(const x of [-.06,0,.06]) for(const y of [-.07,0,.07]) o.push([cx+x*w,cy+y*w,w,0]); return o; };
// Foto ohne Rahmen: Karte kann überall und verschieden groß sein
function anywhere(W,H){
  const o=[], full=Math.min(W,H*CW/CH);
  for(const s of [1,.87,.75,.65,.56,.48,.4]){
    const w=full*s, h=w*CH/CW, st=w*.13;
    const nx=Math.ceil((W-w)/2/st), ny=Math.ceil((H-h)/2/st);
    for(let a=-nx;a<=nx;a++) for(let b=-ny;b<=ny;b++) o.push([W/2+(nx?a/nx:0)*(W-w)/2,H/2+(ny?b/ny:0)*(H-h)/2,w,0]);
  }
  return o;
}
// In allen Sprachen nachsehen: h ist der Fund in der ersten, die übrigen prüfen nur noch dieselbe Stelle
function merge(h,others,im,rounds=2){
  const l=[...h.map(x=>({...x,s:x.s+BONUS}))]; for(const ix of others) l.push(...match(ix,im,[h.pose],1,rounds).slice(0,8));
  l.sort((a,b)=>b.s-a.s); const r=l.slice(0,24); r.pose=h.pose; return r;
}
const BONUS=.01; // kleiner Vorsprung für die zuletzt gescannte Sprache
const LIVE=.84, SURE=.74, TWIN=.04; // Schwellen, siehe README.md
if(typeof module!=='undefined'){ module.exports={feat,sample,parse,match,merge,around,quick,anywhere,NF,CW,CH}; }
else{

/* ---------- Oberfläche ---------- */
let A,$,stream,timer,on=[],main='',prep=0,streak=0,gone=0,lastKey='',skip='',hits=[],sel=0,busy=false,wired=false,session=0,slow=false,tick=0;
let her=''; // zuletzt gewählte Herkunft
const cache={}, cards=new Map();
function index(l){
  return cache[l]??=Promise.all([fetch(`scan/${l}.bin`),fetch(`scan/${l}.json`),A.load(l)]).then(async([b,k])=>{
    if(!b.ok||!k.ok) throw 0;
    for(const s of KATALOG[l]) for(const c of s.c) cards.set(c.key,c);
    const keys=[]; for(const [id,cs] of await k.json()) for(const c of cs.split('\n')) keys.push(`${l}|${id}|${c}`);
    return Object.assign(parse(await b.arrayBuffer(),keys),{l});
  }).catch(e=>{ delete cache[l]; throw e; });
}
const hint=t=>$('hint').textContent=t;
const READY='Karte in den Rahmen halten. Sie wird von selbst erkannt.';
async function open(api){
  A=api; $=A.$; if(!wired) wire(); main=A.first; skip='';
  $('scanLang').innerHTML='<option value="">Alle Sprachen</option>'+A.LANGS.map(([k,n])=>`<option value="${k}">Nur ${n}</option>`).join('');
  $('scan').showModal(); document.activeElement?.blur(); reset(); prepare(); camera();
}
// Zuletzt gescannte Sprache zuerst laden, damit es sofort losgeht. Die übrigen kommen im Hintergrund dazu
let loading=null;
function prepare(){
  const me=++prep, v=$('scanLang').value; on=[]; hint('Kartenliste wird geladen …'); $('shoot').disabled=true;
  return loading=(async()=>{
    for(const l of v?[v]:[main,...A.LANGS.map(x=>x[0]).filter(x=>x!==main)]){
      const ix=await index(l).catch(()=>null); if(me!==prep) return; if(ix){ on.push(ix); if(on.length===1) ready(); }
    }
    if(!on.length) hint('Die Scan-Daten konnten nicht geladen werden. Prüfe die Internetverbindung und öffne den Scanner neu.');
  })();
}
function ready(){ $('shoot').disabled=!(on.length&&stream); if(on.length) hint(stream?READY:'Keine Kamera verfügbar. Wähle unten ein Foto der Karte.'); }
async function camera(){
  if(stream) return;
  const me=++session;
  try{
    const s=await navigator.mediaDevices.getUserMedia({audio:false,video:{facingMode:{ideal:'environment'},width:{ideal:1280},height:{ideal:960}}});
    if(!$('scan').open||me!==session) return s.getTracks().forEach(t=>t.stop());
    stream=s; $('cam').srcObject=s; $('cam').play().catch(()=>{});
    $('torch').hidden=!s.getVideoTracks()[0].getCapabilities?.().torch;
  }catch(e){ stream=null; }
  ready(); loop();
}
function stop(){ session++; clearTimeout(timer); stream?.getTracks().forEach(t=>t.stop()); stream=null; $('cam').srcObject=null; $('torch').hidden=true; }
function reset(){ $('res').hidden=true; $('still').hidden=true; $('guide').hidden=false; $('guide').className=''; streak=0; lastKey=''; }
const cv=document.createElement('canvas'), cx=cv.getContext('2d',{willReadFrequently:true});
// Ausschnitt um den Rahmen holen, Karte dort 126 Punkte breit
function frame(){
  const v=$('cam'); if(!v.videoWidth) return null;
  const b=v.getBoundingClientRect(), g=$('guide').getBoundingClientRect(), k=Math.max(b.width/v.videoWidth,b.height/v.videoHeight);
  const gx=(g.left+g.width/2-b.left-b.width/2)/k+v.videoWidth/2, gy=(g.top+g.height/2-b.top-b.height/2)/k+v.videoHeight/2;
  const gw=g.width/k, w=gw*1.3, h=gw*CH/CW*1.3;
  cv.width=164; cv.height=229; cx.fillRect(0,0,164,229); cx.imageSmoothingQuality='high';
  cx.drawImage(v,gx-w/2,gy-h/2,w,h,0,0,164,229);
  return cx.getImageData(0,0,164,229);
}
function loop(){
  clearTimeout(timer);
  timer=setTimeout(()=>{ if(stream&&on.length&&!busy&&$('res').hidden&&!document.hidden) look(false); if(stream) loop(); },220);
}
// Beste Sprache für dieses Bild. Die zuletzt gescannte ist zuerst dran, passt sie sicher, bleibt es dabei
function best(im,force){
  let b=null; const t=performance.now(), l=slow&&!force&&on.length>2?[on[0],on[1+tick++%(on.length-1)]]:on;
  for(const ix of l){ const h=match(ix,im,quick(82,114.5,126),1,2); if(!b||h[0].s>b.h[0].s) b={h,ix}; if(b.h[0].s>=LIVE) break; }
  if(l.length===on.length&&on.length>2) slow=performance.now()-t>260;
  return b;
}
const full=(ix,im)=>merge(match(ix,im,around(82,114.5,126)),on.filter(x=>x!==ix),im);
function look(force){
  const im=frame(); if(!im) return;
  const {h,ix}=best(im,force), k=h[0].k;
  const same=q=>q&&h.some(x=>x.k===q&&x.s>=h[0].s-TWIN); // gleiche Motive zählen als dieselbe Karte
  if(force) return show(full(ix,im));
  const good=h[0].s>=LIVE;
  if(good&&same(skip)){ gone=0; return hint('Schon erfasst. Halte die nächste Karte in den Rahmen.'); }
  if(!good&&skip&&++gone>3) skip=''; // Karte ist weg: dieselbe darf danach wieder gescannt werden
  streak=good?same(lastKey)?streak+1:1:0; lastKey=good?k:'';
  $('guide').className=good?'hit':'busy';
  if(!skip) hint(READY);
  if(good&&streak>=2){ A.buzz(40); show(full(ix,im)); }
}
function show(h){
  hits=h.map(x=>({c:cards.get(x.k),s:x.s,l:x.l})).filter(x=>x.c); sel=0;
  if(!hits.length) return;
  const sure=hits[0].s>=SURE;
  $('res').hidden=false; $('resIn').innerHTML=`<div id="one"></div><h2>${sure?'Doch eine andere?':'Ist eine davon richtig?'}</h2><div class="alts">${hits.map((x,i)=>`<button data-i="${i}">${pic(x.c)}${A.esc(A.label(x.c))}<br>${A.esc([A.KURZ[x.l],A.nr(x.c),x.c[5],x.c.set.n].filter(Boolean).join(' · '))}</button>`).join('')}</div><button class="btn" id="byName">Nach Name oder Nummer suchen</button>`;
  one(sure);
}
const pic=c=>c[2]||c[6]?`<img alt="" src="${A.esc(A.url(c[2]||c[6]))}">`:'<span class="none">Kein Bild verfügbar</span>';
function one(sure=true){
  const {c,l,s}=hits[sel], n=A.qty(c.key), twins=hits.filter((x,i)=>i!==sel&&x.l===l&&Math.abs(x.s-s)<TWIN).length;
  // Dasselbe Motiv in anderen Sprachen: ein Tipp genügt zum Wechseln
  const other=A.LANGS.map(([k])=>k===l?sel:hits.findIndex(x=>x.l===k&&x.s>=s-.09)).filter(i=>i>=0);
  $('one').innerHTML=`<div class="hitrow">${pic(c)}<div><p class="muted">${sure?'Erkannt':'Unsicher, am ähnlichsten ist'}</p><h2>${A.esc(A.label(c))}</h2><p>${A.esc([A.nr(c),c[5]].filter(Boolean).join(' · '))}<br>${A.esc(c.set.n)}<br>${A.KURZ[l]}</p><p id="scanPreis"></p>${n?`<p>Hast du schon ${n}×</p>`:''}${twins?'<p class="muted">Dieses Motiv gibt es mehrfach. Vergleiche Nummer und Set mit deiner Karte und wähle unten die richtige.</p>':''}</div></div>
  ${other.length>1?`<p class="muted">Sprache der Karte</p><div class="chipz">${other.map(i=>`<button class="chip" data-i="${i}" aria-pressed="${i===sel}">${A.KURZ[hits[i].l]}</button>`).join('')}</div>`:''}
  <p class="muted">Woher hast du sie? (freiwillig)</p><div class="chipz">${A.HER.map(([k,t])=>`<button class="chip" data-h="${k}" aria-pressed="${her===k}">${t}</button>`).join('')}</div>
  <p><button class="btn main" id="take">${n?'Noch eine dazu':'Eintragen'}</button> <button class="btn" id="again">Nicht eintragen</button></p>`;
  A.price(c).then(t=>{ const e=$('scanPreis'); if(e&&t&&hits[sel]?.c===c) e.innerHTML=`<b>${t}</b> <span class="muted">Cardmarket</span>`; });
  document.querySelectorAll('.alts button').forEach((b,i)=>b.setAttribute('aria-pressed',i===sel));
}
function again(){ reset(); if(stream) loop(); ready(); }
async function photo(file){
  if(!file) return;
  busy=true; $('res').hidden=true; hint('Foto wird geprüft …');
  try{
    if(!on.length) await loading; if(!on.length) throw 0;
    const b=await createImageBitmap(file,{imageOrientation:'from-image'}), st=$('still');
    const k=Math.min(1,1200/Math.max(b.width,b.height)); st.width=b.width*k; st.height=b.height*k;
    const sx=st.getContext('2d'); sx.imageSmoothingQuality='high'; sx.drawImage(b,0,0,st.width,st.height);
    st.hidden=false; $('guide').hidden=true;
    const q=300/Math.max(b.width,b.height); cv.width=b.width*q; cv.height=b.height*q; cx.imageSmoothingQuality='high'; cx.drawImage(st,0,0,cv.width,cv.height);
    const im=cx.getImageData(0,0,cv.width,cv.height);
    await new Promise(r=>setTimeout(r,60));
    let f=null; for(let i=0;i<on.length;i++){
      const h=match(on[i],im,anywhere(cv.width,cv.height),5); if(!f||h[0].s>f[0].s) f=h; if(f[0].s>=.8) break;
      if(i===on.length-1&&!$('scanLang').value) await loading; await new Promise(r=>setTimeout(r)); // Rest der Sprachen abwarten
    }
    show(merge(f,on.filter(x=>x.l!==f[0].l),im));
  }catch(e){ reset(); hint('Dieses Foto lässt sich nicht lesen. Versuch es mit einem anderen.'); }
  busy=false;
}
function wire(){
  wired=true;
  A.pull($('res'),()=>{ skip=hits[0]?.c.key||''; again(); });
  $('scanClose').onclick=()=>$('scan').close();
  $('scan').onclose=()=>{ stop(); reset(); A.closed(); };
  $('scanLang').onchange=()=>{ reset(); prepare(); };
  $('shoot').onclick=()=>{ if(on.length&&stream) look(true); };
  $('pick').onclick=()=>$('photo').click();
  $('photo').onchange=e=>{ photo(e.target.files[0]); e.target.value=''; };
  $('torch').onclick=()=>{ const t=stream?.getVideoTracks()[0]; if(!t) return; t.on=!t.on; t.applyConstraints({advanced:[{torch:t.on}]}).catch(()=>{}); };
  $('res').onclick=e=>{
    if(e.target.matches('.hitrow>img')){ const g=e.target.parentNode.classList.toggle('gross'), c=hits[sel].c; if(g&&c[2]) e.target.src=A.url(c[2],1); return; }
    const b=e.target.closest('button'); if(!b) return;
    if(b.dataset.h){ her=her===b.dataset.h?'':b.dataset.h; document.querySelectorAll('#one [data-h]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.h===her)); return; } // gilt auch für die nächsten Karten
    if(b.dataset.i){ sel=+b.dataset.i; one(); $('res').scrollTo({top:0,behavior:'smooth'}); }
    else if(b.id==='take'){ const {c,l}=hits[sel]; A.add(c.key,A.qty(c.key)+1,her); A.buzz(18); skip=hits[0].c.key; if(!$('scanLang').value&&l!==main){ main=l; on.sort((a,b)=>(b.l===l)-(a.l===l)); } A.last(l); again(); hint(`${A.label(c)} (${A.KURZ[l]}) ist eingetragen.`); }
    else if(b.id==='again'){ skip=hits[0].c.key; again(); }
    else if(b.id==='byName'){ const t=A.label(hits[sel].c); $('scan').close(); A.search(t); }
  };
  document.addEventListener('visibilitychange',()=>{ if(!$('scan').open) return; if(document.hidden) stop(); else camera(); });
}
window.Scanner={open};
}
}
