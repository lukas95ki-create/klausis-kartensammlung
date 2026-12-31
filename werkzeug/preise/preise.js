// Holt die Tagespreise von Cardmarket und schreibt sie so, wie die App sie braucht.
// node werkzeug/preise/preise.js <ausgabe.json> [preisdatei.json]
// Quelle ist die offizielle Preisliste, die Cardmarket jede Nacht zum Herunterladen anbietet. Die Webseite wird nicht ausgelesen.
const fs=require('fs'),path=require('path'),root=path.join(__dirname,'../..');
const QUELLE='https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_6.json';
const [ziel='preise.json',datei]=process.argv.slice(2);
async function holen(){
  if(datei) return JSON.parse(fs.readFileSync(datei,'utf8'));
  for(let i=1;;i++){
    try{ const r=await fetch(QUELLE,{signal:AbortSignal.timeout(120000)}); if(!r.ok) throw Error('Antwort '+r.status); return await r.json(); }
    catch(e){ if(i===4) throw e; await new Promise(r=>setTimeout(r,i*15000)); }
  }
}
(async()=>{
  const g=await holen(), stand=String(g.createdAt).slice(0,10), P=new Map(g.priceGuides.map(x=>[x.idProduct,x]));
  // Lieber die Preise von gestern behalten als eine halbe Liste veröffentlichen
  if(P.size<50000||!/^\d{4}-\d\d-\d\d$/.test(stand)) throw Error(`Preisliste unvollständig: ${P.size} Einträge, Stand ${stand}`);
  globalThis.window=globalThis; for(const f of fs.readdirSync(root+'/katalog')) if(/^\w\w\.js$/.test(f)) (0,eval)(fs.readFileSync(`${root}/katalog/${f}`,'utf8'));
  // Welche Karte welches Cardmarket-Produkt ist. Karten mit fester ID "cm123" tragen die Nummer schon in sich
  const Z=JSON.parse(fs.readFileSync(__dirname+'/zuordnung.json','utf8')), out={}, zahl={};
  const cent=x=>Math.round((x||0)*100);
  for(const l in KATALOG) for(const s of KATALOG[l]){
    const m=new Map((Z[l]?.[s.id]||'').split(',').filter(Boolean).map(x=>{ const i=x.lastIndexOf(':'); return [x.slice(0,i),+x.slice(i+1)]; })), r=[];
    for(const c of s.c){
      const k=String(c[7]||c[0]), x=P.get(k.startsWith('cm')?+k.slice(2):m.get(k)); if(!x) continue;
      const holo=cent(x['trend-holo'])||cent(x['avg30-holo']), v=cent(x.trend)||cent(x.avg30)||holo||cent(x.low); if(!v) continue;
      r.push(`${k}:${v}${holo>=100&&holo>v*1.5?'/'+holo:''}`);
    }
    if(r.length){ (out[l]??={})[s.id]=r.join(','); zahl[l]=(zahl[l]||0)+r.length; }
  }
  fs.writeFileSync(ziel,JSON.stringify({stand,l:out})); console.log('Stand',stand,'Karten mit Preis',zahl,(fs.statSync(ziel).size/1e6).toFixed(1)+' MB');
})().catch(e=>{ console.error(e.message); process.exit(1); });
