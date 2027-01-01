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
const quick=(cx,cy,w,t=1)=>{ const o=[]; for(const x of [-.06,0,.06]) for(const y of [-.07,0,.07]) o.push([cx+x*t*w,cy+y*t*w,w,0]); return o; };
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
  const l=[...h]; for(const ix of others) l.push(...match(ix,im,[h.pose],1,rounds).slice(0,8));
  l.sort((a,b)=>b.s-a.s); l.pose=h.pose; return l;
}
/* ---------- Sprache der Karte: liest die Schrift in Namenszeile und unterer Hälfte ---------- */
// Karte 288×400 Punkte grau, davon die Zeilen 0-59 und 196-399. Das Artwork bleibt weg, es verrät nichts über die Sprache.
// Kleines Faltungsnetz, gelernt mit werkzeug/schrift/. Gewichte: scan/schrift.bin, erst je Schicht Maß und Versatz (Float32), dann die Matrizen (Int8)
const SPR=['de','en','ja','ko','zh','tw'], SW=288, SH=400, ZEILEN=[...Array(264).keys()].map(y=>y<60?y:y+136);
const NETZ=[[1,16,5,2],[16,32,3,2],[32,48,3,2],[48,64,3,1],[64,96,3,2],[96,96,3,1,1],[96,7,1,1,2]]; // rein, raus, Kante, Schritt, 1: Eingang dazu, 2: ohne ReLU
function netzlesen(buf){
  let f=0, q=4*2*NETZ.reduce((a,n)=>a+n[1],0);
  return NETZ.map(([C,O,k])=>{ const m=new Float32Array(buf,f,O), b=new Float32Array(buf,f+4*O,O), N=C*k*k, v=new Int8Array(buf,q,O*N), w=new Float32Array(O*N); f+=8*O; q+=O*N;
    for(let i=0;i<w.length;i++) w[i]=v[i]*m[i/N|0]; return {w,b}; });
}
// Faltung. Bild liegt Kanal für Kanal, am Rand mit Nullen aufgefüllt; vier Eingangskanäle auf einmal
function falte(x,H,W,{w,b},[C,O,k,st,art]){
  const p=k>>1, P=W+2*p, Q=H+2*p, h=((Q-k)/st|0)+1, l=((P-k)/st|0)+1, y=new Float32Array(O*h*l), z=p?new Float32Array(C*P*Q):x;
  if(p) for(let c=0;c<C;c++) for(let r=0;r<H;r++) z.set(x.subarray((c*H+r)*W,(c*H+r+1)*W),(c*Q+r+p)*P+p);
  for(let o=0;o<O;o++){
    const Y=y.subarray(o*h*l,(o+1)*h*l).fill(b[o]);
    for(let c=0;c<C;c++) for(let ky=0;ky<k;ky++){
      const j=((o*C+c)*k+ky)*k, w0=w[j], w1=k>1?w[j+1]:0, w2=k>1?w[j+2]:0, w3=k>3?w[j+3]:0, w4=k>3?w[j+4]:0;
      for(let r=0,e=0;r<h;r++){ let f=(c*Q+r*st+ky)*P;
        if(k===3) for(const E=e+l;e<E;e++,f+=st) Y[e]+=w0*z[f]+w1*z[f+1]+w2*z[f+2];
        else if(k===1) for(const E=e+l;e<E;e++,f++) Y[e]+=w0*z[f];
        else for(const E=e+l;e<E;e++,f+=st) Y[e]+=w0*z[f]+w1*z[f+1]+w2*z[f+2]+w3*z[f+3]+w4*z[f+4]; }
    }
    if(art!==2) for(let e=0;e<Y.length;e++) if(Y[e]<0) Y[e]=0;
    if(art===1) for(let e=0,f=o*h*l;e<Y.length;e++) Y[e]+=x[f+e];
  }
  return [y,h,l];
}
// Karte aus dem scharfen Bild holen: je Punkt 2×2 Tastungen, damit feine Schrift nicht flimmert. k: scharfes Bild zu Suchbild
function schriftbild(im,[cx,cy,w,rot],k=1){
  const {data:d,width:W,height:H}=im, o=new Float32Array(SW*ZEILEN.length), m=w*k*(CW/(CW-1))/SW/2, c=Math.cos(rot)*m, s=Math.sin(rot)*m, X0=(cx+.5)*k-.5, Y0=(cy+.5)*k-.5;
  ZEILEN.forEach((z,r)=>{ for(let t=0;t<2;t++) for(let x=0;x<2*SW;x++){
    const u=x-SW+.5, v=2*z+t-SH+.5; let X=X0+u*c-v*s, Y=Y0+u*s+v*c;
    X=X<0?0:X>W-1.01?W-1.01:X; Y=Y<0?0:Y>H-1.01?H-1.01:Y;
    const x0=X|0,y0=Y|0,fx=X-x0,fy=Y-y0,p=(y0*W+x0)*4,q=p+W*4;
    o[r*SW+(x>>1)]+=(1-fy)*((1-fx)*(.299*d[p]+.587*d[p+1]+.114*d[p+2])+fx*(.299*d[p+4]+.587*d[p+5]+.114*d[p+6]))+fy*((1-fx)*(.299*d[q]+.587*d[q+1]+.114*d[q+2])+fx*(.299*d[q+4]+.587*d[q+5]+.114*d[q+6]));
  } });
  let a=0,b=0; for(let i=0;i<o.length;i++) a+=o[i]/=4; a/=o.length; for(const v of o) b+=(v-a)*(v-a); b=Math.sqrt(b/o.length)+8;
  for(let i=0;i<o.length;i++) o[i]=(o[i]-a)/b;
  return o;
}
// Wie gut passt jede Sprache? Logarithmen der Wahrscheinlichkeiten in der Reihenfolge von SPR
function lies(netz,x){
  let H=ZEILEN.length,W=SW; NETZ.forEach((n,i)=>{ [x,H,W]=falte(x,H,W,netz[i],n); });
  const n=H*W, z=new Array(6).fill(0); let m=-1e9,t=0; for(let i=0;i<n;i++) m=Math.max(m,x[6*n+i]);
  for(let i=0;i<n;i++){ const g=Math.exp(x[6*n+i]-m); t+=g; for(let l=0;l<6;l++) z[l]+=g*x[l*n+i]; }
  const e=z.map(v=>v/t), M=Math.max(...e), S=Math.log(e.reduce((a,v)=>a+Math.exp(v-M),0)); return e.map(v=>v-M-S);
}
// Bei gleichem Motiv entscheidet die Schrift: Treffer in unpassender Sprache rutschen nach hinten
function sprich(h,lp){
  if(!lp) return h; const M=Math.max(...lp), r=h.map(x=>({...x,m:x.s,s:x.s+GEWICHT*Math.max(lp[SPR.indexOf(x.l)]-M,-6)})).sort((a,b)=>b.s-a.s); r.pose=h.pose; return r;
}
const GEWICHT=.015;
const LIVE=.84, SURE=.74, TWIN=.04; // Schwellen, siehe README.md
if(typeof module!=='undefined'){ module.exports={feat,sample,parse,match,merge,around,quick,anywhere,schriftbild,netzlesen,lies,sprich,SPR,NF,CW,CH}; }
else{

/* ---------- Oberfläche ---------- */
let A,$,stream,timer,on=[],main='',prep=0,streak=0,gone=0,lastKey='',skip=new Set(),hits=[],sel=0,busy=false,wired=false,session=0,slow=false,tick=0;
let her=''; // zuletzt gewählte Herkunft
const cache={}, cards=new Map(), zeigt=new Map(), ohne={}; // Karten ohne eigenen Abdruck: zeigt je Bild, das sie als Beispiel nutzen, ohne je Sprache und Name
function index(l){
  return cache[l]??=Promise.all([fetch(`scan/${l}.bin`),fetch(`scan/${l}.json`),A.load(l)]).then(async([b,k])=>{
    if(!b.ok||!k.ok) throw 0;
    for(const s of KATALOG[l]) for(const c of s.c) cards.set(c.key,c);
    const keys=[]; for(const [id,cs] of await k.json()) for(const c of cs.split('\n')) keys.push(`${l}|${id}|${c}`);
    const drin=new Set(keys); for(const s of KATALOG[l]) for(const c of s.c) if(!drin.has(c.key)){
      if(c[2]) zeigt.has(c[2])?zeigt.get(c[2]).push(c.key):zeigt.set(c[2],[c.key]);
      if(c[1]) ((ohne[l]??={})[c[1]]??=[]).push(c);
    }
    return Object.assign(parse(await b.arrayBuffer(),keys),{l});
  }).catch(e=>{ delete cache[l]; throw e; });
}
const hint=t=>$('hint').textContent=t;
const ERFASST='Schon erfasst. Halte die nächste Karte in den Rahmen.', READY='Karte in den Rahmen halten. Sie wird von selbst erkannt.';
async function open(api){
  A=api; $=A.$; if(!wired) wire(); main=A.first; skip=new Set();
  $('scan').showModal(); document.activeElement?.blur(); reset(); prepare(); camera();
}
// Zuletzt gescannte Sprache zuerst laden, damit es sofort losgeht. Die übrigen kommen im Hintergrund dazu.
// Welche zuerst da ist, ist fürs Ergebnis egal: die Schrift auf der Karte entscheidet, fehlt deren Liste noch, wird darauf gewartet
let loading=null, netz=null;
const add=ix=>{ if(ix&&!on.includes(ix)) on.push(ix); };
function prepare(){
  const me=++prep; on=[];
  netz||fetch('scan/schrift.bin').then(r=>r.ok?r.arrayBuffer():null).then(b=>{ if(b) netz=netzlesen(b); }).catch(()=>{});
  hint('Kartenliste wird geladen …'); $('shoot').disabled=true;
  return loading=(async()=>{
    for(const l of [main,...A.LANGS.map(x=>x[0]).filter(x=>x!==main)]){
      const ix=await index(l).catch(()=>null); if(me!==prep) return; if(ix){ add(ix); if(on.length===1) ready(); }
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
const gc=document.createElement('canvas'), gx2=gc.getContext('2d',{willReadFrequently:true}), FEIN=3;
// Ausschnitt um den Rahmen holen, Karte dort 126 Punkte breit. Dasselbe Bild dreimal so fein für die Schrift
function frame(){
  const v=$('cam'); if(!v.videoWidth) return null;
  const b=v.getBoundingClientRect(), g=$('guide').getBoundingClientRect(), k=Math.max(b.width/v.videoWidth,b.height/v.videoHeight);
  const gx=(g.left+g.width/2-b.left-b.width/2)/k+v.videoWidth/2, gy=(g.top+g.height/2-b.top-b.height/2)/k+v.videoHeight/2;
  const gw=g.width/k, w=gw*1.3, h=gw*CH/CW*1.3;
  cv.width=164; cv.height=229; cx.fillRect(0,0,164,229); cx.imageSmoothingQuality='high';
  cx.drawImage(v,gx-w/2,gy-h/2,w,h,0,0,164,229);
  gc.width=164*FEIN; gc.height=229*FEIN; gx2.imageSmoothingQuality='high'; gx2.drawImage(v,gx-w/2,gy-h/2,w,h,0,0,gc.width,gc.height);
  return cx.getImageData(0,0,164,229);
}
function loop(){
  clearTimeout(timer);
  timer=setTimeout(()=>{ if(stream&&on.length&&!busy&&$('res').hidden&&!document.hidden) look(false); if(stream) loop(); },220);
}
// Beste Liste für dieses Bild. Die vom letzten Treffer ist zuerst dran, an derselben Stelle. Langsame Geräte prüfen je Bild nur zwei Listen, reihum
// Gesucht wird abwechselnd eng um die Rahmenmitte und weiter außen, falls die Karte nicht genau im Rahmen liegt
let heiss=null, ort=null, weit=0;
function best(im,force){
  const o=heiss&&on.includes(heiss)?[heiss,...on.filter(x=>x!==heiss)]:on;
  let b=null; const t=performance.now(), l=slow&&!force&&o.length>2?[o[0],o[1+(tick++>>1)%(o.length-1)]]:o;
  const g=quick(82,114.5,126,weit++%2&&!force?2.2:1); if(heiss) g.unshift(ort);
  for(const ix of l){ const h=match(ix,im,g,1,2); if(!b||h[0].s>b.h[0].s) b={h,ix}; if(b.h[0].s>=LIVE) break; }
  if(l.length===on.length&&on.length>2) slow=performance.now()-t>260;
  heiss=b.h[0].s>=LIVE?b.ix:null; ort=b.h.pose;
  return b;
}
const full=(ix,im)=>merge(match(ix,im,[ort,...around(82,114.5,126)]),on.filter(x=>x!==ix),im);
/* Schrift lesen. Mehrere Bilder derselben Karte zählen zusammen, bis die Sprache klar ist */
let lp=null, reads=0;
function read(h,feinbild,k){ if(!netz) return; const p=lies(netz,schriftbild(feinbild,h.pose,k)); lp=lp?lp.map((v,i)=>v+p[i]):p; reads++; }
const spricht=()=>{ if(!lp) return null; const M=Math.max(...lp), p=lp.map(v=>Math.exp(v-M)), s=p.reduce((a,b)=>a+b,0), i=p.indexOf(1); return {l:SPR[i],p:1/s}; };
// Passt die Schrift zu keinem Fund, kommen die Karten dieser Sprache ohne eigenen Abdruck dran: erst die mit demselben Bild, sonst die mit
// demselben Namen, zeitlich nächste Ausgabe zuerst. Die Nummer ist dann nur geraten, darum gilt das als unsicher
function leihen(h){
  const g=spricht(); if(!g||g.p<.6||h.some(x=>x.l===g.l&&x.s>=h[0].s-.06)) return h;
  const o=cards.get(h[0].k), t=Date.parse(o?.set.d)||0, fern=c=>Math.abs((Date.parse(c.set.d)||0)-t);
  let neu=[...new Set(h.filter(x=>x.s>=h[0].s-TWIN).flatMap(x=>zeigt.get(cards.get(x.k)?.[2])||[]))].filter(k=>k.startsWith(g.l+'|')).map(k=>({k,s:h[0].s,l:g.l}));
  if(!neu.length&&o&&g.p>=.8) neu=[...ohne[g.l]?.[o[1]]||[]].sort((a,b)=>fern(a)-fern(b)).slice(0,8).map(c=>({k:c.key,s:h[0].s,l:g.l,u:1}));
  const r=[...neu,...h]; r.pose=h.pose; return r;
}
const fein=()=>gx2.getImageData(0,0,gc.width,gc.height);
function look(force){
  const im=frame(); if(!im) return;
  const {h,ix}=best(im,force), k=h[0].k;
  const same=q=>q&&h.some(x=>x.k===q&&x.s>=h[0].s-TWIN); // gleiche Motive zählen als dieselbe Karte
  if(force){ lp=null; reads=0; return urteil(ix,im,true); }
  const good=h[0].s>=LIVE;
  if(good&&h.some(x=>skip.has(x.k)&&x.s>=h[0].s-TWIN)){ gone=0; return hint(ERFASST); }
  if(!good&&skip.size&&++gone>3) skip=new Set(); // Karte ist weg: dieselbe darf danach wieder gescannt werden
  streak=good?same(lastKey)?streak+1:1:0; lastKey=good?k:''; if(streak<2){ lp=null; reads=0; }
  $('guide').className=good?'hit':'busy';
  if(!skip.size) hint(READY);
  if(good&&streak>=2) urteil(ix,im,false);
}
function urteil(ix,im,force){
  const h=full(ix,im);
  if(!force&&h.some(x=>skip.has(x.k)&&x.s>=h[0].s-.06)){ h.forEach(x=>x.s>=h[0].s-.06&&skip.add(x.k)); gone=0; return hint(ERFASST); } // eben eingetragen, nur in einer anderen Liste gefunden
  read(h,fein(),FEIN); const s=spricht();
  const mehr=new Set(h.filter(x=>x.s>=h[0].s-.09).map(x=>x.l)).size>1||on.length<A.LANGS.length;
  if(s&&mehr&&!force&&s.p<.97&&reads<5) return hint('Kurz ruhig halten, ich lese die Schrift …');
  if(s&&s.p>=.6&&!on.some(x=>x.l===s.l)){ // Liste dieser Sprache lädt noch: vorziehen und kurz warten
    hint('Karte gefunden. Ihre Sprache wird noch geladen …'); busy=true; const me=prep;
    index(s.l).then(add).catch(()=>{}).then(()=>{ busy=false; if(me!==prep||!$('scan').open||!$('res').hidden) return; if(!force) A.buzz(40); show(sprich(leihen(full(ix,im)),lp)); });
    return;
  }
  if(!force) A.buzz(40); show(sprich(leihen(h),lp));
}
function show(h){
  hits=h.map(x=>({c:cards.get(x.k),s:x.s,m:x.m,l:x.l,u:x.u})).filter(x=>x.c).slice(0,24); sel=0;
  if(!hits.length) return;
  const sure=!hits[0].u&&(hits[0].m??hits[0].s)>=SURE;
  $('res').hidden=false; $('resIn').innerHTML=`<div id="one"></div><h2>${sure?'Doch eine andere?':'Ist eine davon richtig?'}</h2><div class="alts">${hits.map((x,i)=>`<button data-i="${i}">${pic(x.c)}${A.esc(A.label(x.c))}<br>${A.esc([A.KURZ[x.l],A.nr(x.c),x.c[5],x.c.set.n].filter(Boolean).join(' · '))}</button>`).join('')}</div><button class="btn" id="byName">Nach Name oder Nummer suchen</button>`;
  one(sure);
}
const pic=c=>c[2]||c[6]?`<img alt="" src="${A.esc(A.url(c[2]||c[6]))}">`:'<span class="none">Kein Bild verfügbar</span>';
function one(sure=true){
  const {c,l,s}=hits[sel], n=A.qty(c.key), twins=hits.filter((x,i)=>i!==sel&&x.l===l&&Math.abs(x.s-s)<TWIN).length; // gleiche Sprache, also gleicher Abzug
  // Dasselbe Motiv in anderen Sprachen: ein Tipp genügt zum Wechseln
  const other=A.LANGS.map(([k])=>k===l?sel:hits.findIndex(x=>x.l===k&&(x.m??x.s)>=(hits[sel].m??s)-.09)).filter(i=>i>=0);
  const g=spricht(), fremd=sel===0&&g&&g.p>.95&&g.l!==l;
  $('one').innerHTML=`<div class="hitrow">${pic(c)}<div><p class="muted">${sure?'Erkannt':'Unsicher, am ähnlichsten ist'}</p><h2>${A.esc(A.label(c))}</h2><p>${A.esc([A.nr(c),c[5]].filter(Boolean).join(' · '))}<br>${A.esc(c.set.n)}<br>${A.KURZ[l]}</p><p id="scanPreis"></p>${n?`<p>Hast du schon ${n}×</p>`:''}${fremd?`<p class="muted">Die Schrift sieht nach ${A.LANGS.find(x=>x[0]===g.l)?.[1]} aus. In dieser Sprache finde ich die Karte nicht.</p>`:''}${twins?'<p class="muted">Dieses Motiv gibt es mehrfach. Vergleiche Nummer und Set mit deiner Karte und wähle unten die richtige.</p>':''}</div></div>
  ${other.length>1?`<p class="muted">Sprache der Karte</p><div class="chipz">${other.map(i=>`<button class="chip" data-i="${i}" aria-pressed="${i===sel}">${A.KURZ[hits[i].l]}</button>`).join('')}</div>`:''}
  <p class="muted">Woher hast du sie? (freiwillig)</p><div class="chipz">${A.HER.map(([k,t])=>`<button class="chip" data-h="${k}" aria-pressed="${her===k}">${t}</button>`).join('')}</div>
  <p><button class="btn main" id="take">${n?'Noch eine dazu':'Eintragen'}</button> <button class="btn" id="again">Nicht eintragen</button></p>`;
  A.price(c).then(t=>{ const e=$('scanPreis'); if(e&&t&&hits[sel]?.c===c) e.innerHTML=`<b>${t}</b> <span class="muted">Cardmarket</span>`; });
  document.querySelectorAll('.alts button').forEach((b,i)=>b.setAttribute('aria-pressed',i===sel));
}
// Dasselbe Motiv in allen Sprachen: gilt als schon erfasst, solange die Karte im Bild bleibt
const motiv=()=>new Set(hits.filter(x=>(x.m??x.s)>=Math.max(...hits.map(y=>y.m??y.s))-.09).map(x=>x.c.key));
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
    lp=null; reads=0; let f=null; for(let i=0;i<on.length;i++){
      const h=match(on[i],im,anywhere(cv.width,cv.height),5); if(!f||h[0].s>f[0].s) f=h; if(f[0].s>=.8) break;
      if(i===on.length-1) await loading; await new Promise(r=>setTimeout(r)); // Rest der Sprachen abwarten
    }
    read(f,sx.getImageData(0,0,st.width,st.height),st.width/cv.width); const s=spricht();
    if(s&&!on.some(x=>x.l===s.l)) add(await index(s.l).catch(()=>null));
    show(sprich(leihen(merge(f,on.filter(x=>x.l!==f[0].l),im)),lp));
  }catch(e){ reset(); hint('Dieses Foto lässt sich nicht lesen. Versuch es mit einem anderen.'); }
  busy=false;
}
function wire(){
  wired=true;
  A.pull($('res'),()=>{ skip=motiv(); again(); });
  $('scanClose').onclick=()=>$('scan').close();
  $('scan').onclose=()=>{ stop(); reset(); A.closed(); };
  $('shoot').onclick=()=>{ if(on.length&&stream) look(true); };
  $('pick').onclick=()=>$('photo').click();
  $('photo').onchange=e=>{ photo(e.target.files[0]); e.target.value=''; };
  $('torch').onclick=()=>{ const t=stream?.getVideoTracks()[0]; if(!t) return; t.on=!t.on; t.applyConstraints({advanced:[{torch:t.on}]}).catch(()=>{}); };
  $('res').onclick=e=>{
    if(e.target.matches('.hitrow>img')){ const g=e.target.parentNode.classList.toggle('gross'), c=hits[sel].c; if(g&&c[2]) e.target.src=A.url(c[2],1); return; }
    const b=e.target.closest('button'); if(!b) return;
    if(b.dataset.h){ her=her===b.dataset.h?'':b.dataset.h; document.querySelectorAll('#one [data-h]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.h===her)); return; } // gilt auch für die nächsten Karten
    if(b.dataset.i){ sel=+b.dataset.i; one(); $('res').scrollTo({top:0,behavior:'smooth'}); }
    else if(b.id==='take'){ const {c,l}=hits[sel]; A.add(c.key,A.qty(c.key)+1,her); A.buzz(18); skip=motiv(); if(l!==main){ main=l; on.sort((a,b)=>(b.l===l)-(a.l===l)); } A.last(l); again(); hint(`${A.label(c)} (${A.KURZ[l]}) ist eingetragen.`); }
    else if(b.id==='again'){ skip=motiv(); again(); }
    else if(b.id==='byName'){ const t=A.label(hits[sel].c); $('scan').close(); A.search(t); }
  };
  document.addEventListener('visibilitychange',()=>{ if(!$('scan').open) return; if(document.hidden) stop(); else camera(); });
}
window.Scanner={open};
}
}
