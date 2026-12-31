const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const R='/home/user/klausis-kartensammlung/';
for(const s of [192,512]){const p=await b.newPage({viewport:{width:s,height:s}});await p.setContent(`<style>body{margin:0;width:${s}px;height:${s}px;background:radial-gradient(circle at 50% 30%,#3a3e4a,#14151a 72%);overflow:hidden;position:relative}
i{position:absolute;left:50%;top:50%;width:${s*.37}px;height:${s*.517}px;border-radius:${s*.045}px;margin:-${s*.265}px 0 0 -${s*.185}px;transform-origin:50% 118%}
.a{background:#4b505d;transform:rotate(-17deg)}.b{background:#8b90a0;transform:rotate(-1deg) translateX(0)}.c{background:linear-gradient(112deg,#8ff2df,#a3caff 26%,#dfb8ff 52%,#ffcfa6 76%,#f8f2a4);transform:rotate(15deg);box-shadow:0 ${s*.02}px ${s*.07}px #000a}
.c::after{content:"";position:absolute;inset:9% 10% 44%;border-radius:${s*.022}px;background:#14151acc}.c::before{content:"";position:absolute;left:10%;right:34%;top:64%;height:7%;border-radius:9px;background:#14151a99;box-shadow:0 ${s*.055}px 0 #14151a55}</style><i class=a></i><i class=b></i><i class=c></i>`);await p.screenshot({path:R+`icon-${s}.png`});}
await b.close()})()
