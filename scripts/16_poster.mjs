// Prints each poster page to an A0 PDF (vector) and a small PNG preview, with headless Chrome.
// node scripts/16_poster.mjs poster/poster_diagonais_en.html ...
import {spawn} from 'child_process';import fs from 'fs';import path from 'path';import os from 'os';
const CHROME='C:/Program Files/Google/Chrome/Application/chrome.exe',PORT=9395;
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'poster-'));
const ch=spawn(CHROME,['--headless=new','--disable-gpu','--hide-scrollbars','--remote-debugging-port='+PORT,'--user-data-dir='+tmp,'about:blank'],{stdio:'ignore'});
const quit=code=>{ch.kill();process.exit(code)};
setTimeout(()=>{console.log('TIMEOUT');quit(1)},600000);
let l;for(let i=0;i<80&&!l;i++){try{l=(await(await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find(x=>x.type==='page')}catch{await new Promise(r=>setTimeout(r,150))}}
const ws=new WebSocket(l.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let n=0;const w={},err=[];
ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id)w[d.id](d.result??d);if(d.method==='Runtime.exceptionThrown')err.push(d.params.exceptionDetails.exception?.description)};
const c=(method,params={})=>new Promise(r=>{w[++n]=r;ws.send(JSON.stringify({id:n,method,params}))});
const ev=async e=>(await c('Runtime.evaluate',{expression:e,returnByValue:true})).result?.value;
const sleep=t=>new Promise(r=>setTimeout(r,t));
await c('Page.enable');await c('Runtime.enable');
// the poster is 841 x 1189 mm = 3179 x 4494 CSS px
await c('Emulation.setDeviceMetricsOverride',{width:3179,height:4494,deviceScaleFactor:.25,mobile:false});
for(const f of process.argv.slice(2)){
  const url='file:///'+path.resolve(f).replace(/\\/g,'/');
  await c('Page.navigate',{url});
  for(let i=0;i<300;i++){await sleep(100);if(await ev('!!document.body&&!!document.body.dataset.escala'))break}
  const info=await ev(`'escala '+document.body.dataset.escala+', colunas '+document.body.dataset.colunas+', metodologia '+Math.round(document.getElementById('met').getBoundingClientRect().height)+' de '+document.querySelector('.baixo').clientHeight+' px'`);
  const shot=(await c('Page.captureScreenshot',{format:'png'})).data;
  fs.writeFileSync(f.replace(/\.html$/,'_previa.png'),Buffer.from(shot,'base64'));
  const pdf=await c('Page.printToPDF',{paperWidth:841/25.4,paperHeight:1189/25.4,marginTop:0,marginBottom:0,marginLeft:0,marginRight:0,printBackground:true,preferCSSPageSize:true});
  fs.writeFileSync(f.replace(/\.html$/,'.pdf'),Buffer.from(pdf.data,'base64'));
  console.log(path.basename(f),'|',info);
}
console.log('erros',err);quit(0);
