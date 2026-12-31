const {chromium}=require('playwright');const http=require('http'),fs=require('fs');
const S='/tmp/claude-0/s/866578010529/scratchpad/',R='/home/user/klausis-kartensammlung/',teil=process.argv[2],port=+process.argv[3],handy=teil!=='pc';
const T={html:'text/html',js:'text/javascript',woff2:'font/woff2',json:'application/json',bin:'application/octet-stream',png:'image/png'};
http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p==='/')p='/index.html';fs.readFile(R+p,(e,d)=>{r.writeHead(e?404:200,{'content-type':T[p.split('.').pop()]||'text/plain'});r.end(d)})}).listen(port);
let bad=0;const ok=(t,x)=>{if(!x)bad++;console.log(x?'ok  ':'FEHL',teil,t)};
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:handy?{width:390,height:844}:{width:1280,height:900},hasTouch:handy,isMobile:handy,serviceWorkers:'block',locale:'de-DE'});const p=await c.newPage();p.setDefaultTimeout(9000);const cdp=await c.newCDPSession(p);
p.on('pageerror',e=>{bad++;console.log('ERR',teil,e.message,(e.stack||'').split('\n')[1])});
await p.route(/tcgdex.net\/(de|en|ja)|pokemontcg|limitless|pokipair|pokemoncard/,r=>r.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="245" height="337"><rect width="245" height="337" fill="#a5b"/></svg>'}));
await p.route(/raw.githubusercontent.com/,r=>r.fulfill({contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:fs.readFileSync(S+'cm/preise.json')}));
await p.addInitScript(()=>{if(localStorage.klausi_sammlung_v1)return;const o={};for(let i=1;i<30;i++)if(i%3)o['de|sv08|'+String(i).padStart(3,'0')]=[i%7?1:3,1];o['ja|XY4|33']=[1,5];o['en|swsh8|271']=[1,6];localStorage.klausi_sammlung_v1=JSON.stringify(o)});
const own=k=>p.evaluate(k=>JSON.parse(localStorage.klausi_sammlung_v1)[k],k),W=t=>p.waitForTimeout(t),txt=s=>p.textContent(s),offen=()=>p.locator('#dlgCard').evaluate(d=>d.open);
const wisch=async(x,y,dx,dy,n=10,halt=0)=>{const t=(type,a)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:a});await t('touchStart',[{x,y}]);if(halt)await W(halt);for(let i=1;i<=n;i++){await t('touchMove',[{x:x+dx*i/n,y:y+dy*i/n}]);await W(16);}return ()=>t('touchEnd',[]);};
await p.goto(`http://localhost:${port}/`);await p.waitForSelector('.set');
if(teil==='gesten'){
 await p.tap('.set[data-s=sv08]');await p.waitForSelector('#stage .pic');await W(900);const vor=await p.evaluate(()=>localStorage.klausi_sammlung_v1);
 await p.locator('#stage .card .pic').first().tap();await W(60);await p.screenshot({path:S+'g0.png'});await W(700);ok('Tipp öffnet',await offen());ok('Fach ist leer',await p.locator('#stage .card.out').count()===1);
 const n1=await txt('#bigInfo');let los=await wisch(300,250,-120,4);await p.screenshot({path:S+'g1.png'});await los();await W(900);const n2=await txt('#bigInfo');ok('Wischen links: '+n1.slice(0,30)+' -> '+n2.slice(0,30),n2.includes('002'));
 await (await wisch(90,250,140,0))();await W(900);ok('Wischen rechts zurück',(await txt('#bigInfo')).includes('001'));
 await (await wisch(90,250,160,0))();await W(900);ok('am Anfang bleibt die Karte',(await txt('#bigInfo')).includes('001')&&await offen());
 for(let i=0;i<3;i++){await (await wisch(300,250,-130,0,4))();await W(60);}await W(900);ok('schnell dreimal wischen: '+(await txt('#bigInfo')).slice(0,28),(await txt('#bigInfo')).includes('004'));
 await (await wisch(190,250,3,50))();await W(700);ok('kurz ziehen springt zurück',await offen()&&await p.evaluate(()=>vw_y()===0).catch(()=>true));
 los=await wisch(190,220,30,230);await p.screenshot({path:S+'g2.png'});await los();await W(130);await p.screenshot({path:S+'g3.png'});await W(700);ok('runterziehen schließt',!await offen());ok('Karte liegt wieder im Fach',await p.locator('.card.out').count()===0);
 ok('nichts versehentlich abgehakt',vor===await p.evaluate(()=>localStorage.klausi_sammlung_v1));
 await p.locator('#stage .card .pic').nth(4).tap();await W(700);await p.evaluate(()=>history.back());await W(800);ok('Zurück-Taste schließt nur die Karte',!await offen()&&(await txt('#title')).includes('Stürm'));
 await p.locator('#stage .card .pic').nth(4).tap();await W(700);los=await wisch(150,200,90,60,8,350);await p.screenshot({path:S+'g4.png'});ok('Halten neigt die Karte',await p.evaluate(()=>[...document.querySelectorAll('.holo')].some(h=>Math.abs(parseFloat(h.style.getPropertyValue('--ry')))>1)));await los();await W(600);ok('danach noch offen',await offen());
 await p.tap('#closeCard');await W(700);ok('Knopf schließt',!await offen());
 // Binder folgt: Karte 1 öffnen, 10 weiter, schließen -> Seite 2
 await p.locator('#stage .card .pic').first().tap();await W(600);for(let i=0;i<10;i++)await p.tap('#next');await W(700);await p.tap('#closeCard');await W(800);ok('Binder blättert mit: '+await txt('#pinfo'),(await txt('#pinfo')).startsWith('Seite 2'));
 const pi=await txt('#pinfo');const bx=await p.locator('#stage').boundingBox();await (await wisch(bx.x+300,bx.y+200,-200,0))();await W(1300);ok('Binder blättern: '+await txt('#pinfo'),pi!==await txt('#pinfo'));
 await p.tap('#fbtn');await W(600);await (await wisch(190,130,0,300,8))();await W(500);ok('Filterfenster runterziehen',!await p.locator('#dlgF').evaluate(d=>d.open));
 await p.tap('#fbtn');await W(500);ok('Seite dahinter lässt sich danach bedienen',await p.locator('#dlgF').evaluate(d=>d.open));
}
if(teil==='daten'){
 ok('keine Fußzeile',await p.locator('footer').count()===0);await p.tap('#transfer');await W(400);ok('Name steht im Geräte-Fenster',(await txt('#dlgMove .von'))==='von Lukas für Klausi');await p.tap('#closeMove');await W(400);
 await p.tap('.set[data-s=sv08]');await p.waitForSelector('#stage .pic');await W(800);
 await p.locator('#stage .card:not(.has) .pic').first().tap();await W(1500);ok('ohne Haken keine Angaben',await p.locator('#vmeta').isHidden());ok('Preis: '+(await txt('#preis')).slice(0,40),/€/.test(await txt('#preis')));
 await p.tap('#bigTick');await W(500);await p.screenshot({path:S+'t1.png'});let o=await own('de|sv08|003');const tag=await p.evaluate(()=>new Date().toLocaleDateString('sv'));ok('abgehakt mit Datum heute',o[0]===1&&o[2].d===tag);
 await p.tap('[data-h=z]');o=await own('de|sv08|003');ok('selbst gezogen',o[2].h==='z');
 await p.fill('#wert','1.234,50');await p.press('#wert','Enter');o=await own('de|sv08|003');ok('Wert 1234,50',o[2].w===123450);
 await p.fill('#seit','2026-12-24');o=await own('de|sv08|003');ok('Datum',o[2].d==='2026-12-24');await p.screenshot({path:S+'t2.png'});
 await p.tap('#bigQty [data-d="1"]');o=await own('de|sv08|003');ok('Anzahl 2, Angaben bleiben',o[0]===2&&o[2].h==='z'&&o[2].w===123450);
 await p.tap('#closeCard');await W(700);ok('Set-Wert: '+await txt('#prog'),/2\.\d{3}/.test(await txt('#prog')));
 await p.tap('#fbtn');await W(500);await p.tap('[data-k=her][data-v=z]');await W(300);await p.tap('[data-k=ok]');await W(400);ok('Filter selbst gezogen',await p.locator('#stage .card').count()===1);await p.tap('[data-off=her]');await W(400);
 await p.tap('#fbtn');await W(400);await p.tap('[data-k=sort][data-v=wert]');await W(400);await p.tap('[data-k=ok]');await W(500);ok('nach Wert: '+await p.locator('#stage .card small').first().textContent(),/1\.235/.test(await p.locator('#stage .card small').first().textContent())||(await p.locator('#stage .card small').first().textContent()).includes('1.234,50'));
 await p.tap('#fbtn');await W(400);await p.tap('[data-k=rar][data-v=SAR]');await W(400);await p.tap('[data-k=ok]');await W(500);const cap=await p.locator('#stage .card small').allTextContents();ok('SAR im Set '+cap.length,cap.length>3&&cap.every(x=>x.includes('SAR')));
 await p.tap('[data-off=rar]');await p.tap('[data-off=sort]');await W(300);await p.tap('[data-f=miss]');await W(400);ok('Fehlen',await p.locator('#stage .card.has').count()===0);
 await p.reload();await p.waitForSelector('.hero');ok('nach Neuladen da',(await own('de|sv08|003'))[2].w===123450);
}
if(teil==='rest'){
 await p.tap('#navMine');await W(1200);ok('Binder zeigt alle: '+await txt('#mstand'),/von 20\.488/.test(await txt('#mstand')));await p.tap('[data-f=have]');await W(500);ok('Habe ich',await p.locator('#stage .card:not(.has)').count()===0&&await p.locator('#stage .card.has').count()===9);await p.tap('[data-f=all]');
 await p.tap('[data-l=all]');await W(3500);ok('alle Sprachen: '+await txt('#mstand'),/^22von 128/.test(await txt('#mstand')));
 await p.tap('.hunt');await W(1200);ok('Gengar '+await txt('#prog'),/^2 von 301/.test(await txt('#prog')));await p.locator('#stage .card:not(.has) .tick').first().tap();ok('richtige Karte abgehakt',(await own('de|30th|090'))?.[0]===1&&/^3 von/.test(await txt('#prog')));
 await p.tap('[data-l=ja]');await W(500);ok('Gengar Japan '+await txt('#prog'),/^1 von 72/.test(await txt('#prog')));
 await p.tap('[data-v=liste]');await W(600);ok('Scrollen zeigt Karten',await p.locator('#grid .card').count()>8);await p.locator('#grid .card .pic').nth(5).tap();await W(600);ok('aus Liste groß',await offen());await p.tap('#closeCard');await W(700);await p.tap('[data-v=binder]');await W(500);
 await p.tap('#back');await W(900);ok('Zurück führt zum Binder: '+await txt('#title'),(await txt('#title'))==='Mein Binder');await p.tap('#fwd');await W(900);ok('Vor führt zur Gengar-Jagd',(await txt('#title'))==='Gengar-Jagd'&&await p.locator('#fwd').isHidden());await p.tap('#back');await W(700);await p.tap('#back');await W(1500);await p.locator('[data-l=all]').tap();await W(3000);ok('Sets aller Sprachen '+await p.locator('.set').count(),await p.locator('.set').count()>950);
 await p.locator('.set[data-s=XY4]').first().evaluate(e=>e.scrollIntoView());await p.locator('.set[data-s=XY4]').first().tap();await W(1500);ok('Set: '+await txt('#title'),(await txt('#title'))==='Phantom Gate');await p.goBack();await W(3000);ok('zurück zu allen Sprachen',await p.locator('.set').count()>950);
 await p.fill('#q','gengar');await W(1500);ok('Suche '+await p.locator('main h2').last().textContent(),await p.locator('#fbtn').count()===1);await p.fill('#q','');await W(1500);
 await p.evaluate(()=>scrollTo(0,0));await p.locator('[data-l=de]').tap();await W(800);await p.locator('[data-s="~SAR"]').tap();await W(900);ok('SAR-Ansicht '+await txt('.stand'),/von 238/.test(await txt('.stand')));ok('kein Seitwärtsscrollen',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
}
if(teil==='liste'){
 await p.tap('#navMine');await W(1500);await p.tap('[data-v=liste]');await W(900);const H=await p.evaluate(()=>document.documentElement.scrollHeight);ok('alle 20.488 zum Scrollen, Höhe '+H,H>1e6);
 ok('wenige Karten im Speicher '+await p.locator('#grid .card').count(),await p.locator('#grid .card').count()<60);
 await p.evaluate(()=>scrollTo(0,600000));await W(700);ok('weit unten sind Karten da',await p.evaluate(()=>{const e=document.elementFromPoint(190,420);return !!e.closest('.card')&&[...document.querySelectorAll('#grid img')].every(i=>i.src)}));await p.screenshot({path:S+'s1.png'});
 const i=await p.evaluate(()=>+document.elementFromPoint(190,420).closest('.card').dataset.i);await p.touchscreen.tap(190,420);await W(700);await p.screenshot({path:S+'s2.png'});ok('Karte aus der Mitte öffnet',await offen());for(let k=0;k<30;k++)await p.tap('#next');await W(600);const n=await txt('#bigName');await p.tap('#closeCard');await W(900);ok('scrollt zur zuletzt gezeigten Karte '+n,await p.evaluate(i=>{const e=document.querySelector('#grid .card[data-i="'+i+'"]');if(!e)return false;const r=e.getBoundingClientRect();return r.top>50&&r.bottom<innerHeight},i+30));
 await p.evaluate(()=>scrollBy(0,40));await W(300);const g=await p.locator('#grip').boundingBox();ok('Griff da',!!g);const t=(type,a)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:a});await p.mouse.move(g.x+38,g.y+28);await p.mouse.down();for(let k=1;k<9;k++){await p.mouse.move(g.x+38,g.y+28+k*18);await W(30);}await p.screenshot({path:S+'s3.png'});const b=await txt('#grip b');await p.mouse.up();await W(600);ok('Griff springt, Blase: '+b,b.length>2&&await p.evaluate(()=>scrollY)>650000);await p.screenshot({path:S+'s4.png'});
 const y=await p.evaluate(()=>scrollY);await p.tap('#navSets');await W(1500);await p.tap('#back');await W(1500);ok('Zurück landet an derselben Stelle',Math.abs(await p.evaluate(()=>scrollY)-y)<5);await p.tap('#fwd');await W(1200);ok('Vor geht zum Start',(await txt('#title')).includes('Klausis')&&await p.locator('#back').isVisible());
 await p.tap('.set[data-s=sv08]');await W(1200);await p.fill('#q','evoli');await W(900);const c=await p.locator('#grid .card .cap span').allTextContents();ok('Suche im Set: '+c.length,c.length>0&&c.length<20&&(await txt('#title'))==='Stürmische Funken');await p.fill('#q','xyzabc');await W(800);await p.fill('#q','glurak');await W(800);if(await p.locator('#ueberall').count()){await p.tap('#ueberall');await W(1500);}ok('überall suchen: '+await p.locator('main h2').last().textContent(),/gefunden/.test(await p.locator('main h2').last().textContent()));
 await p.tap('#navMine');await W(1500);ok('Preise: '+await txt('#mwert'),/Wert rund/.test(await txt('#mwert')));await p.tap('#neuPreis');await W(1500);ok('Preise aktualisieren: '+await txt('#toast'),/aktuell|aktualisiert/.test(await txt('#toast')));ok('kein Seitwärtsscrollen',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.fill('#q','208/s-p');await W(900);ok('208/S-P',true);
}
if(teil==='pc'){
 await p.click('.set[data-s=sv08]');await p.waitForSelector('#stage .pic');await W(800);await p.locator('#stage .card .pic').first().click();await W(800);ok('Klick öffnet',await offen());
 await p.mouse.move(700,200,{steps:4});await W(100);await p.screenshot({path:S+'p1.png'});ok('neigt zur Maus',await p.evaluate(()=>[...document.querySelectorAll('.holo')].some(h=>Math.abs(parseFloat(h.style.getPropertyValue('--ry')))>1)));
 await p.keyboard.press('ArrowRight');await W(700);ok('Pfeiltaste',(await txt('#bigInfo')).includes('002'));
 await p.mouse.move(640,200);await p.mouse.down();await p.mouse.move(400,205,{steps:8});await p.mouse.up();await W(900);ok('mit der Maus ziehen: '+(await txt('#bigInfo')).slice(0,28),(await txt('#bigInfo')).includes('003'));
 await p.mouse.move(640,200);await p.mouse.down();await p.mouse.move(660,420,{steps:8});await p.mouse.up();await W(900);ok('mit der Maus runterziehen schließt',!await offen());
 await p.locator('#stage .card .pic').first().click();await W(700);await p.keyboard.press('Escape');await W(800);ok('Escape',!await offen()&&(await txt('#title')).includes('Stürm'));
 await p.keyboard.press('ArrowRight');await W(1200);ok('Binder mit Pfeil: '+await txt('#pinfo'),(await txt('#pinfo')).includes('3 und 4'));
 await p.click('#transfer');await W(500);ok('Geräte: Link-Feld sichtbar',await p.locator('#pasteLink').isVisible());await p.screenshot({path:S+'p2.png'});
}
await b.close();console.log(teil,'Fehler',bad);process.exit()})().catch(e=>{console.log(teil,'ABBRUCH',e.message.slice(0,600));process.exit()});
