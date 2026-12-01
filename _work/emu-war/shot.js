const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/reel.html');await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>window.ready);
const fs=require('fs');const mode=process.argv[2]||'keys';const fps=30;
const total=await p.evaluate(()=>window.TOTAL);
if(mode==='keys'){fs.mkdirSync('keys',{recursive:true});const starts=await p.evaluate(()=>S.map(s=>[s.t0,s.dur]));
 let i=0;for(const [t0,d] of starts){i++;const t=t0+d*0.8;await p.evaluate(t=>setTime(t),t);await p.screenshot({path:`keys/k${String(i).padStart(2,'0')}.png`});}}
else{const st=parseFloat(process.argv[3]||0), en=parseFloat(process.argv[4]||total);fs.mkdirSync('frames',{recursive:true});
 for(let i=Math.round(st*fps);i<Math.round(en*fps);i++){await p.evaluate(t=>setTime(t),i/fps);await p.screenshot({path:`frames/f${String(i).padStart(5,'0')}.png`});}}
console.log('total',total);await b.close();})();
