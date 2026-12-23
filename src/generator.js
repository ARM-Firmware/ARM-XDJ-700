'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)]
// Retain the pristine page for offline use, before file selection or language changes.
const pristine='<!doctype html>\n'+document.documentElement.outerHTML
$('#offline').href=URL.createObjectURL(new Blob([pristine],{type:'text/html;charset=utf-8'}))
const owner=location.hostname.match(/^([a-z0-9-]+)\.github\.io$/i),project=location.pathname.split('/')[1]
if(owner&&/^[\w.-]+$/.test(project)&&!project.endsWith('.html')){
 $('#repo').href='https://github.com/'+owner[1]+'/'+project;$('#repo').hidden=false
}
const dict={
 empty:['Seleziona o trascina qui il file','Choose or drop your file here'],checking:['Verifica in corso…','Checking file…'],valid:['File verificato','Verified file'],multiple:['Seleziona un solo UPD','Select just one UPD'],wrong:['Modello o versione errati','Wrong model or version'],hash:['SHA-256 diverso dall’originale','SHA-256 differs from original'],zip:['ZIP non valido. Prova con l’UPD estratto.','Invalid ZIP. Try the extracted UPD.'],size:['Dimensione del file non valida','Invalid file size'],support:['Apri il generatore in un browser desktop aggiornato, via HTTPS o da file locale.','Open in a current desktop browser via HTTPS or as a local file.'],internal:['Verifica fallita. Nessun UPD disponibile. Azzera i file e riprova.','Check failed. No UPD available. Reset the files and retry.'],read:['Lettura degli originali','Reading original files'],patch:['Applicazione delle modifiche','Applying changes'],compress:['Compressione del firmware','Compressing firmware'],package:['Creazione UPD','Packaging UPD'],verify:['Verifica SHA-256','Verifying SHA-256'],reset:['Annulla','Cancel'],resetFiles:['Azzera file','Reset files'],done:['MAIN 3.12 TEST pronta. Verifica la copia USB.','MAIN 3.12 TEST is ready. Check the USB copy.'],retry:['Seleziona di nuovo','Select again'],change:['Clicca per sostituire','Click to replace']
}
const picks=all('.pick'),inputs=all('.file input'),build=$('#build'),accept=$('#accept'),statusBox=$('#status'),progress=$('progress'),dl=$('#download')
let lang=0,worker,url,busy=false,phase='',states=['empty','empty'],pct=0
const text=k=>dict[k][lang]
function render(){
 picks.forEach((b,i)=>{
  const key=states[i],ok=key==='valid',error=!ok&&!['empty','checking'].includes(key)
  b.classList.toggle('ok',ok);b.classList.toggle('error',error)
  b.disabled=busy||key==='checking'||!worker
  b.querySelector('use').setAttribute('href',ok?'#tick':'#up')
  b.querySelector('b').textContent=text(key)
  b.querySelector('span').textContent=ok?text('change'):error?text('retry'):b.dataset.name+' / ZIP'
 })
 build.disabled=busy||!worker||!accept.checked||!states.every(v=>v==='valid')||!!url
 accept.disabled=busy
 $('#reset').textContent=text(busy?'reset':'resetFiles')
 $('.result').hidden=!url
 build.hidden=!!url
 progress.hidden=!busy;progress.value=pct
 statusBox.className=phase&&!busy&&!url?'error':''
 statusBox.textContent=phase?text(phase)+(busy?' · '+pct+'%':''):''
}
function translate(en){
 lang=+en;document.documentElement.lang=en?'en':'it'
 all('[data-en]').forEach(n=>{n.dataset.it??=n.textContent;n.textContent=en?n.dataset.en:n.dataset.it})
 $('#it').setAttribute('aria-pressed',!en);$('#en').setAttribute('aria-pressed',en)
 render()
}
let usbKey=''
const usbStatus=$('#usbstatus'),usbFile=$('#usbfile')
Object.assign(dict,{
 copied:['Nome e SHA-256 corretti. Il file corrisponde ad ARM 3.12 TEST.','Correct name and SHA-256. File matches ARM 3.12 TEST.'],
 rename:['Contenuto corretto. Rinomina il file XDJ700M.UPD e verifica di nuovo.','Contents match. Rename the file to XDJ700M.UPD and check again.'],
 old311:['Hai selezionato MAIN 3.11 TEST. Sostituiscila con la 3.12 e ripeti la verifica.','This is MAIN 3.11 TEST. Replace it with 3.12 and check again.'],
 old310:['Hai selezionato MAIN 3.10 TEST. Sostituiscila con la 3.12 e ripeti la verifica.','This is MAIN 3.10 TEST. Replace it with 3.12 and check again.'],
 old309:['Hai selezionato MAIN 3.09 TEST. Sostituiscila con la 3.12 e ripeti la verifica.','This is MAIN 3.09 TEST. Replace it with 3.12 and check again.'],
 old308:['Hai selezionato MAIN 3.08 TEST. Sostituiscila con la 3.12 e ripeti la verifica.','This is MAIN 3.08 TEST. Replace it with 3.12 and check again.'],
 old307:['Hai selezionato MAIN 3.07 TEST. Sostituiscila con la 3.12 e ripeti la verifica.','This is MAIN 3.07 TEST. Replace it with 3.12 and check again.'],
 old306:['Hai selezionato MAIN 3.06 TEST. Sostituiscila con la 3.12 e ripeti la verifica.','This is MAIN 3.06 TEST. Replace it with 3.12 and check again.'],
 mismatch:['Il file non corrisponde ad ARM 3.12 TEST. Non installarlo.','File does not match ARM 3.12 TEST. Do not install it.'],
 unreadable:['Lettura non riuscita. Controlla la chiavetta.','Could not read the file. Check the drive.']
})
function showUSB(){
 usbStatus.className=usbKey==='copied'?'good':usbKey==='checking'?'':'error'
 usbStatus.textContent=usbKey?text(usbKey):''
}
$('#usbcheck').onclick=()=>{usbKey='';showUSB();usbFile.click()}
usbFile.onchange=async()=>{
 const file=usbFile.files[0];usbFile.value=''
 if(!file)return
 $('#usbcheck').disabled=true;usbKey='checking';showUSB()
 try{
  if(!window.crypto?.subtle)usbKey='support'
  else if(file.size!==18607530 && file.size!==18607452 && file.size!==18606282 && file.size!==18605112 && file.size!==18604956 && file.size!==18604488)usbKey='mismatch'
  else{
   const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',await file.arrayBuffer()))
   const digest=Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('')
   usbKey=digest==='e7e4aa3ce05843440bcd941dccc836e19a6095b07fa785c240e98e2a49cea931'?'old311':digest==='34bde5aab82b36a1d3546d08cbf994558d8acedda92db195c33cd5fe3acfefb0'?'old310':digest==='41def26d45840db3d3c9eead90e26a9736b55d127cbd91db3ccb752d3bc206d0'?'old309':digest==='5f97ea6e12dcbfe851f36786847bdb2f313f72e5be4aa6117ab7b5466881c759'?'old308':digest==='0efb278a8c8c9ce778e9ddef08e834d101911e663dea724e825e2d54e1577591'?'old307':digest==='ab458431c86b0cd901bdcc4c1ff38f2990bf10d1f342614c444818a468eee87e'?'old306':digest!==$('.footline code').textContent?'mismatch':file.name==='XDJ700M.UPD'?'copied':'rename'
  }
 }catch{usbKey='unreadable'}
 finally{$('#usbcheck').disabled=false;showUSB()}
}
$('#en').onclick=()=>{translate(true);showUSB()};$('#it').onclick=()=>{translate(false);showUSB()}
// The offline copy and mirrors never opt into online metrics.
const armCount=(()=>{
 const off=()=>{}
 if(location.origin!=='https://arm-firmware.github.io'||!location.pathname.startsWith('/ARM-XDJ-700/')||self!==top||navigator.webdriver)return off
 const panel=$('#audience'),manage=$('#stats-change'),key='arm:xdj700:metrics:1'
 if(navigator.globalPrivacyControl===true||navigator.doNotTrack==='1'||!crypto?.getRandomValues)return off
 const newId=()=>Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join('')
 const host=(()=>{try{return new URL(document.referrer).hostname}catch{return ''}})()
 const from=!host?'Direct':/(^|\.)(reddit\.com|redd\.it)$/.test(host)?'Reddit':/(^|\.)google\.[a-z.]+$/.test(host)?'Google':/(^|\.)github\.com$/.test(host)?'GitHub':/(^|\.)(instagram\.com|facebook\.com|t\.co|x\.com|youtube\.com)$/.test(host)?'Social':'Other'
 function choice(){
  try{
   const o=JSON.parse(localStorage.getItem(key))
   if(o&&Date.now()<o.expires&&(o.id===false||/^[a-f0-9]{32}$/.test(o.id)))return o.id
   if(o)localStorage.removeItem(key)
  }catch{}
 }
 let viewId=''
 function send(kind){
  try{
   const id=choice()
   if(!id)return
   if(kind==='view'){
    if(viewId===id||document.visibilityState!=='visible')return
    viewId=id
   }
   const body=['309',kind,id,newId(),from].join('|')
   const deliver=retry=>fetch('https://arm-xdj700-eventi.area-di-lavo-5326.chatgpt.site/v1/hit',{method:'POST',credentials:'omit',cache:'no-store',referrerPolicy:'no-referrer',redirect:'error',keepalive:true,body}).then(r=>{if(r.status>=500)throw Error()}).catch(()=>{if(retry)setTimeout(()=>{if(choice()===id)deliver(false)},1600)})
   deliver(true)
  }catch{}
 }
 function update(){
  panel.hidden=choice()!==undefined
  manage.hidden=!panel.hidden
  send('view')
 }
 function set(ok){
  try{localStorage.setItem(key,JSON.stringify({id:ok?(choice()||newId()):false,expires:Date.now()+2592000000}))}catch{panel.hidden=true;return}
  update()
 }
 manage.onclick=()=>{panel.hidden=false;panel.scrollIntoView({block:'center'});$('#stats-no').focus({preventScroll:true})}
 $('#stats-yes').onclick=()=>set(true)
 $('#stats-no').onclick=()=>set(false)
 addEventListener('storage',e=>{if(e.key===key||!e.key)update()})
 document.addEventListener('visibilitychange',()=>send('view'))
 dl.addEventListener('click',e=>{if(e.isTrusted&&!e.defaultPrevented&&url&&dl.href===url&&!dl.closest('[hidden]'))send('download')})
 update()
 return send
})()
function clearOutput(){
 if(url)URL.revokeObjectURL(url)
 url=null;dl.removeAttribute('href');phase='';pct=0
}
function init(){
 worker?.terminate();worker=null;busy=false;clearOutput()
 states=['empty','empty'];accept.checked=false;inputs.forEach(i=>i.value='')
 let blob
 try{
  if(!window.crypto?.subtle||!window.DecompressionStream)throw Error()
  blob=URL.createObjectURL(new Blob([$('#worker').textContent],{type:'text/javascript'}))
  worker=new Worker(blob)
  worker.onerror=()=>{worker?.terminate();worker=null;states=['empty','empty'];clearOutput();busy=false;phase='internal';render()}
  worker.onmessage=({data:d})=>{
   if(d.id!=null)states[d.id]=d.valid?'valid':d.err
   else if(d.err){phase=d.err;busy=false}
   else if(d.ready){
    busy=false;phase='done'
    url=URL.createObjectURL(new Blob([d.ready],{type:'application/octet-stream'}))
    dl.href=url
    armCount("build")
   }else{pct=d.value;phase=d.phase}
   render()
  }
 }catch{phase='support'}finally{if(blob)URL.revokeObjectURL(blob)}
 render()
}
function choose(files,id){
 if(!files.length||picks[id].disabled)return
 clearOutput();accept.checked=false
 if(files.length===1){states[id]='checking';worker.postMessage({op:'check',id,file:files[0]})}
 else{states[id]='multiple';worker.postMessage({op:'reset',id})}
 render()
}
for(const ev of ['dragover','drop'])document.addEventListener(ev,e=>e.preventDefault())
picks.forEach((b,i)=>{
 b.onclick=()=>inputs[i].click()
 inputs[i].onchange=()=>{choose(inputs[i].files,i);inputs[i].value=''}
 b.ondragover=e=>{e.preventDefault();if(!b.disabled)b.classList.add('drag')}
 b.ondragleave=()=>b.classList.remove('drag')
 b.ondrop=e=>{e.preventDefault();b.classList.remove('drag');choose(e.dataTransfer.files,i)}
})
$('#reset').onclick=init;accept.onchange=()=>{if(url&&!accept.checked)clearOutput();render()}
build.onclick=()=>{if(build.disabled)return;busy=true;phase='read';render();worker.postMessage({op:'build'})}
init();translate(!navigator.language.toLowerCase().startsWith('it'))
