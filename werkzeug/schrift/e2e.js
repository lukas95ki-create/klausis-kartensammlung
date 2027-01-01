// Echter Ablauf im Browser: Kamera zeigt eine Karte in Sprache X, App steht auf Deutsch. node e2e.js <sprache> <port>
const {chromium}=require('playwright'),fs=require('fs'),cp=require('child_process'),S='/tmp/claude-0/s/866578010529/scratchpad/spr/';const l=process.argv[2],port=process.argv[3],von=+process.argv[4]||0;
const man=JSON.parse(fs.readFileSync(S+'t_'+l+'.man'));
(async()=>{const srv=cp.spawn('python3',['-m','http.server',port,'--bind','127.0.0.1'],{cwd:'/home/user/klausis-kartensammlung',stdio:'ignore'});await new Promise(r=>setTimeout(r,600));
const fd=fs.openSync(S+'t_'+l+'.raw'),b0=Buffer.alloc(547*763*4);fs.readSync(fd,b0,0,b0.length,von*b0.length);fs.writeFileSync(S+`c_${l}${port}.raw`,b0);
cp.execFileSync('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','547x763','-i',S+`c_${l}${port}.raw`,'-vf',`scale=${process.argv[5]||620}:-2,pad=1280:960:(ow-iw)/2:(oh-ih)/2-${process.env.HOCH||48}:color=0x3a4048,loop=9:1:0`,'-r','10','-pix_fmt','yuv420p',S+`c_${l}${port}.y4m`]);
const b=await chromium.launch({args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-video-capture='+S+`c_${l}${port}.y4m`]});
const c=await b.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,permissions:['camera'],serviceWorkers:'block'});const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));if(process.env.BREMSE){const cd=await c.newCDPSession(p);await cd.send('Emulation.setCPUThrottlingRate',{rate:+process.env.BREMSE})}await p.goto(`http://127.0.0.1:${port}/`);await p.waitForSelector('.set');const t=Date.now();await p.click('#scanBtn');
const hin=[];const iv=setInterval(async()=>{try{const h=await p.textContent('#hint');if(h!==hin.at(-1))hin.push(h)}catch(e){}},150);
await p.waitForSelector('#take',{timeout:+process.env.WARTE||45000}).catch(()=>console.log('nichts erkannt'));clearInterval(iv);const ms=Date.now()-t;await p.waitForTimeout(700);
console.log(l,'soll',man[von],'| ist',(await p.textContent('.hitrow').catch(()=>'-')).replace(/\s+/g,' ').slice(0,90),'|',ms+'ms |',hin.map(x=>x.slice(0,40)).join(' > '));
if(await p.isVisible('#take')){await p.click('#take');await p.waitForTimeout(3500);console.log('   gespeichert',await p.evaluate(()=>localStorage.klausi_sammlung_v1),'| danach:',await p.textContent('#hint'),'| offen:',await p.isVisible('#take'))}
await p.screenshot({path:S+`e2e_${l}.png`});await b.close();srv.kill();process.exit()})().catch(e=>{console.log(l,e.message.slice(0,300));process.exit(1)});
