// Illustrative data, no player or user data involved.
const tracks=[
 ['Night Signal','Studio Ovest','143.0','Am','#ff9695','#8c323a'],
 ['Luci lontane (Extended Midnight Club Mix)','Alessandro Riva & Marco De Luca','139.0','F#m','#64d8ff','#065386'],
 ['North Circuit','Nima','140.0','Bm','#ff8299','#8f2343'],
 ['Solar Return','Monte Rosa','140.0','C','#ffd24b','#77510a'],
 ['Low Tide','West Eleven','141.5','Em','#69f898','#00653c'],
 ['No Gravity','M. Luci','143.0','F','#58f3cd','#006050'],
 ['Signals From The Other Side','Linea Milano','143.0','Gm','#799dff','#152e84']]
const modes=all('.mode'),pads=all('.pad'),list=$('#list'),mobileMotion=matchMedia('(prefers-reduced-motion: reduce)')
let alt=0,gate=true,scheme=0,stop=mobileMotion.matches,play=0,mark=0,last=0,focusTrack=0,opened=false
function measure(){
 all('#list em').forEach(e=>{
   const dx=e.parentElement.clientWidth-e.offsetWidth
   e.classList.toggle('long',dx<0)
   e.style.setProperty('--travel',Math.min(0,dx)+'px')
 })
}
function select(i){
 focusTrack=i
 const [title,artist,bpm,key,col]=tracks[i]
 $('#trackName').textContent=title;$('#artistName').textContent=artist
 $('#bpm').textContent=bpm+'0';$('#key').textContent=key;$('#key').style.color=col
 all('#list button').forEach((b,j)=>b.setAttribute('aria-pressed',j===i))
 $('#list .long')?.getBoundingClientRect()
 measure()
}
tracks.forEach(([title,artist,bpm,key,col,dark],i)=>{
 const b=document.createElement('button')
 b.style.cssText='--note:'+col+';--dark:'+dark+';--hue:'+(48*i)+'deg'
 b.innerHTML='<span class="tile"></span><span><em>'+title+'</em></span><span><em>'+artist+'</em></span><b>'+bpm+'</b><strong>'+key+'</strong>'
 if([1,2,3,6].includes(i))b.className='played'
 b.onclick=()=>select(i)
 list.append(b)
})
modes.forEach((b,i)=>b.onclick=()=>{
 modes.forEach((m,j)=>m.setAttribute('aria-pressed',j===i));list.hidden=!i;$('#perform').hidden=!!i
 $('#compare').hidden=!i
 $('#palette').hidden=$('#pause').hidden=!!i
 if(i){select(opened?focusTrack:1);opened=true}
})
new ResizeObserver(measure).observe(list)
const cueColors=['#52fb8c','#ff5958','#20dfff','#ee67ff','#ff872d','#ffff53','#a666ff','#42ffd9']
function bank(){
 $('#bank small').textContent=alt?'E–H':'A–D'
 pads.forEach((p,i)=>{
  p.textContent='ABCDEFGH'[alt+i];p.style.setProperty('--pad',cueColors[alt+i])
 })
}
$('#bank').onclick=()=>{alt=4-alt;bank()}
$('#gate').onclick=()=>{gate=!gate;$('#gate').setAttribute('aria-pressed',gate)}
$('#palette').onclick=()=>{
 if(!list.hidden)modes[0].click()
 scheme=(scheme+1)%3;$('#palette').textContent=['3-Band','RGB','Blue'][scheme]+' ⟳';draw()
}
const pause=$('#pause')
function update(){pause.textContent=stop?'▶':'Ⅱ';pause.setAttribute('aria-pressed',!stop);draw()}
pause.onclick=()=>{stop=!stop;update()}
let held=null
function down(p,i){
 if(held)return
 const x=(i+alt)*419
 held={p,rewind:stop&&gate,x}
 p.classList.add('on');play=x;draw()
}
function up(p){
 if(held?.p!==p)return
 if(held.rewind&&stop)play=held.x
 p.classList.remove('on');held=null;draw()
}
pads.forEach((p,i)=>{
 p.onpointerdown=e=>{p.setPointerCapture(e.pointerId);down(p,i)}
 p.onlostpointercapture=p.onpointercancel=p.onblur=()=>up(p)
 p.onkeydown=e=>{if([' ','Enter'].includes(e.key)){e.preventDefault();down(p,i)}}
 p.onkeyup=()=>up(p)
})
window.addEventListener('blur',()=>pads.forEach(up))
const canvas=$('#wave'),ctx=canvas.getContext('2d'),mini=$('#overview').getContext('2d')
const random=x=>Math.abs(Math.sin(x*179.217+56)*8157.47)%1
function draw(){
 const t=Math.floor(play), pal=[['#008cff','#ffb627','#fffcda'],['#ff4a42','#df54ff','#79efef'],['#116ace','#46c6ff','#d6ffff']][scheme]
 ctx.clearRect(0,0,1250,300)
 const anchor=470
 for(let x=0;x<1250;x+=2){
  const k=x+t-anchor+26,q=(k%190+190)%190,r=random(k>>1)
  const kick=Math.exp(-q/50)*(103+25*Math.cos(q/9)),hat=Math.exp(-q%95/20)*70
  const body=(9+13*Math.pow(Math.sin(k/47),2))*(.5+r*.8),f=1+.09*Math.sin(k/97)
  const heights=[body+(kick+hat*.3)*f*(.81+.16*r),body*.76+hat*.75+kick*.13,body*.5+hat*(.35+.72*r)]
  for(let i=0;i<3;i++){const h=heights[i];ctx.fillStyle=pal[i];ctx.fillRect(x,150-h,2,h*2)}
  if(q<2){ctx.fillStyle=(k%760+760)%760<2?'#ff6436':'#b8d5ee';ctx.fillRect(x,0,3,18);ctx.fillRect(x,282,3,18)}
 }
 ctx.fillStyle='#fff';ctx.fillRect(anchor,0,4,300);ctx.fillStyle='#ff642e'
 ctx.beginPath();ctx.moveTo(anchor-10,0);ctx.lineTo(anchor+14,0);ctx.lineTo(anchor+2,15);ctx.fill()
 mini.clearRect(0,0,1000,60)
 for(let x=0;x<1000;x+=3){
  let h=(19+random(x)*33)*(1-.5*Math.pow(Math.cos(x/62),14))
  for(let j=2;j>=0;j--){mini.fillStyle=pal[j];mini.fillRect(x,58-(j+1)*h/3,2,(j+1)*h/3)}
 }
 mini.fillStyle='white';mini.fillRect(277+(t%4800)/10,0,5,60)
}
function tick(time){
 if(time-last>31){
   if((!stop||held)&&!$('#perform').hidden&&canvas.getBoundingClientRect().bottom>=0){
    play+=Math.min(60,time-last)*.19;draw()
   }
   last=time
 }
 requestAnimationFrame(tick)
}
bank();select(0);update();requestAnimationFrame(tick)


function moveRow(direction){
 const n=(focusTrack+direction+tracks.length)%tracks.length
 select(n)
 all('#list button')[n].focus({preventScroll:true})
}
list.addEventListener('keydown',e=>{
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){
  e.preventDefault()
  moveRow(e.key==='ArrowDown'?1:-1)
 }
})
$('#trylist').onclick=()=>{
 focusTrack=1
 compareRows(false)
 modes[1].click()
 $('.demo').scrollIntoView({block:'center',behavior:mobileMotion.matches?'instant':'smooth'})
 all('#list button')[1].focus({preventScroll:true})
}

function compareRows(previous){
 list.classList.toggle('previous',previous)
 $('#before').setAttribute('aria-pressed',previous)
 $('#after').setAttribute('aria-pressed',!previous)
 measure()
}
$('#before').onclick=()=>compareRows(true)
$('#after').onclick=()=>compareRows(false)
