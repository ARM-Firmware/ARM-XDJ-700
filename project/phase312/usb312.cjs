const {chromium}=require("playwright"),fs=require("fs"),path=require('path'),assert=require('node:assert/strict')
const {pathToFileURL}=require('url'),hash=b=>require('crypto').createHash('sha256').update(b).digest('hex')
;(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true})
 try{
 const p=await b.newPage({offline:true})
 const net=[],errors=[],results=[]
 p.on('request',e=>{if(/^https?:/.test(e.url()))net.push(e.url())})
 p.on('pageerror',e=>errors.push(e.message))
 const html=path.resolve('Verifica_USB_312.html')
 await p.goto(pathToFileURL(html).href)
 const file='XDJ700M.UPD'
 const output=fs.readFileSync('qa/native_03f0f277ee/analysis/package312/MAIN_proposed_component.bin')
 const step=async(buffer,pattern,good=false,name=file)=>{
  const prior=await p.innerText('#result')
  await p.setInputFiles('#file',{name,mimeType:'application/octet-stream',buffer})
  await p.waitForFunction(prev=>{const el=document.querySelector('#result');return !document.querySelector('#file').disabled && el.innerText!==prev && !el.innerText.includes('in corso')},prior)
  let s=await p.innerText('#result')
  assert.match(s,pattern);assert.equal(await p.getAttribute('#result','class'),good?'ok':'bad');results.push(s)
 }
 await step(output,/Nome e SHA-256 corretti/,true)
 await step(fs.readFileSync('../../outputs/ARM_XDJ700_MAIN_3.10_TEST/'+file),/Hai selezionato MAIN 3[.]10 TEST/)
 await step(fs.readFileSync('../../outputs/ARM_XDJ700_MAIN_3.11_TEST/'+file),/Hai selezionato MAIN 3[.]11 TEST/)
 for(const i of [9,8,7,6])await step(fs.readFileSync('../../outputs/ARM_XDJ700_MAIN_3.0'+i+'_TEST/'+file),new RegExp('Hai selezionato MAIN 3[.]0'+i+' TEST'))
 await step(output,/Correggi il nome/,false,'XDJ700.UPD')
 const corrupt=Buffer.from(output);corrupt[53]^=32;await step(corrupt,/non corrisponde/)
 await step(output.subarray(0,89),/Dimensione errata/)
 assert.equal(errors.length+net.length,0)
 const r={results,net,errors,upd:hash(output),checker:hash(fs.readFileSync(html))}
 fs.writeFileSync('qa/usbcheck.json',JSON.stringify(r,null,2))
 console.log(results.length,r.upd)
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
