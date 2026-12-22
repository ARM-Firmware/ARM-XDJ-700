/* ARM 3.10 TEST • GPL-3.0 • Runs in a private Web Worker. No network or storage. */
'use strict';
const spec=[
 ['XDJ700.UPD',17371335,'73edec9802da51672257c2599efc04209dc92478fcbaa1a0425b3b122e33f99c',18601864,'1875381b56d065a2b0a97a63b64ead5ce71397c521b7a62713c5bb4a0e055939'],
 ['XDJ1KMK2.UPD',25396389,'6fd2a5002b297b86fb8a5931d3debf1b607ff6abaf9d49cd737d3a530002dbcd',29275684,'46aaaed98179157c523cd2797ecd3223862387a8baec21c9d4dffba87a1237df']
]
const expected='34bde5aab82b36a1d3546d08cbf994558d8acedda92db195c33cd5fe3acfefb0'
const appHash='1cc7e13875dbc1f5599e9abcb46caabbb2ae6cc2e907e7df12d666778f625a28'
const decoder=new TextDecoder(),encoder=new TextEncoder()
function check(cond,key='internal'){if(!cond)throw Error(key)}
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('')
const view=b=>new DataView(b.buffer,b.byteOffset,b.byteLength)
const progress=(value,phase)=>postMessage({value,phase})
async function inflate(bytes,type,limit){
 const source=new Blob([bytes]).stream().pipeThrough(new DecompressionStream(type)).getReader()
 const out=new Uint8Array(limit)
 let p=0
 try{
  for(;;){
   const {value,done}=await source.read()
   if(done)return out.subarray(0,p)
   check(p+value.length<=limit,'zip')
   out.set(value,p);p+=value.length
  }
 }finally{await source.cancel().catch(()=>{})}
}
async function fromZip(data,id){
 const dv=view(data),u16=n=>dv.getUint16(n,true),u32=n=>dv.getUint32(n,true)
 let end=data.length-22
 while(end>=Math.max(0,data.length-65557)&&(u32(end)!==0x06054b50||end+22+u16(end+20)!==data.length))--end
 check(end>=0&&u32(end)===0x06054b50&&u32(end+4)===0,'zip')
 const count=u16(end+10)
 let offset=u32(end+16),entry
 check(count&&count<=256&&u16(end+8)===count&&offset+u32(end+12)===end,'zip')
 for(let j=0;j<count;j++){
  const p=offset
  check(p+46<=end&&u32(p)===0x02014b50,'zip')
  offset=p+46+u16(p+28)+u16(p+30)+u16(p+32)
  check(offset<=end,'zip')
  const name=decoder.decode(data.subarray(p+46,p+46+u16(p+28))).replaceAll('\\','/')
  if(name.startsWith('__MACOSX/')||!name.toUpperCase().endsWith('.UPD'))continue
  check(!entry,'multiple')
  entry={name:name.split('/').pop().toUpperCase(),ofs:u32(p+42),size:u32(p+24),len:u32(p+20),mode:u16(p+10),flags:u16(p+8)}
 }
 check(entry&&entry.name===spec[id][0]&&entry.size===spec[id][1],'wrong')
 const {ofs,size,len,mode,flags}=entry
 check(!(flags&1)&&ofs+30<end&&u32(ofs)===0x04034b50&&u16(ofs+8)===mode&&(mode===0||mode===8),'zip')
 const at=ofs+30+u16(ofs+26)+u16(ofs+28)
 check(at+len<=u32(end+16),'zip')
 const block=data.subarray(at,at+len)
 return mode?await inflate(block,'deflate-raw',size):block
}
async function extract(file,id){
 check(file.size>8&&file.size<=48000000,'size')
 let bytes=new Uint8Array(await file.arrayBuffer())
 if(view(bytes).getUint32(0,true)===0x04034b50){
  try{bytes=await fromZip(bytes,id)}catch(e){if(['wrong','multiple'].includes(e.message))throw e;throw Error('zip')}
 }
 check(bytes.length===spec[id][1],'wrong')
 check(await hash(bytes)===spec[id][2],'hash')
 return bytes
}
function mainImage(b,outputLength){
 const m=/^(\d+)\r\n(?:\d+\r\n)*/.exec(decoder.decode(b.subarray(0,100)))
 check(m)
 const end=m[0].length+Number(m[1])-2
 const mem=new Uint8Array(0x1000000).fill(255)
 function hex(n){return n<=57?n-48:(n&31)+9}
 function byte(i){return hex(b[i])*16+hex(b[i+1])}
 for(let i=m[0].length+32;i<end;){
  const n=b[i+1]-47,stop=i+4+byte(i+2)*2
  check(stop+2<=end&&b[stop]===13&&b[stop+1]===10)
  if(n>=2&&n<=4){
   let a=0,p=i+4
   for(let j=0;j<n;j++,p+=2)a=256*a+byte(p)
   for(;p<stop-2;p+=2)mem[a++]=byte(p)
  }
  i=stop+2
 }
 return unpack(mem.subarray(0x40004,0x40004+view(mem).getUint32(0x40000,true)),outputLength)
}
function unpack(s,n){
 const dst=new Uint8Array(n),ring=new Uint8Array(4096).fill(32)
 let at=0,q=0,w=4078
 while(at<s.length){
  const f=s[at++]
  for(let k=1;k<256&&at<s.length;k*=2){
   if(f&k){ring[w]=dst[q++]=s[at++];w=(w+1)&4095}
   else{
    const lo=s[at++],hi=s[at++],x=((hi&240)<<4)|lo
    for(let i=0;i<3+(hi&15);i++){ring[w]=dst[q++]=ring[(x+i)&4095];w=(w+1)&4095}
   }
  }
 }
 check(q===n&&at===s.length)
 return dst
}
async function apply(a,m){
 const payload=await inflate(Uint8Array.from(atob(delta),v=>v.charCodeAt(0)),'gzip',4600000)
 const cmd=view(payload),out=new Uint8Array(20368432)
 out.set(a)
 let p=0,prev=0
 while(p<payload.length){
  const kind=payload[p++],at=cmd.getUint32(p,true),n=cmd.getUint32(p+4,true);p+=8
  check(kind<=2&&n>0&&at>=prev&&at+n<=out.length);prev=at+n
  if(kind===0){check(p+n<=payload.length);for(let i=0;i<n;i++)out[at+i]^=payload[p++]}
  else{
   const base=kind===1?m:a,start=cmd.getUint32(p,true);p+=4
   check(start+n<=base.length);out.set(base.subarray(start,start+n),at)
  }
 }
 check(await hash(out)===appHash)
 return out
}
/* Equivalent to the project's lzss_optimal.cs. 19 rolling costs and a single
   byte array reused for match lengths then choices. Never put this on the UI thread. */
function compress(src){
 const n=src.length,counts=new Uint8Array(n),positions=new Uint16Array(n)
 const head=new Int32Array(65536).fill(-1),prev=new Int32Array(4096).fill(-1)
 for(let i=0;i<n-2;i++){
  const h=((src[i]*257+src[i+1])*257+src[i+2])&65535,limit=Math.min(n-i,18)
  let best=0,where=0
  for(let j=head[h];j>=0&&j<i&&i-j<=4096;){
   let len=0
   while(len<limit&&src[j+len]===src[i+len])len++
   if(len>best){best=len;where=j;if(best===limit)break}
   const x=prev[j&4095];if(x>=j)break;j=x
  }
  if(i<=4078){
   let len=0;while(len<limit&&src[i+len]===32)len++
   if(len>best){best=len;where=-18}
  }
  counts[i]=best;positions[i]=(where+4078)&4095
  prev[i&4095]=head[h];head[h]=i
  if((i&262143)===0)progress(25+Math.floor(i/n*42),'compress')
 }
 const cost=new Int32Array(19)
 for(let i=n-1;i>=0;i--){
  let best=9+cost[(i+1)%19],chosen=1
  for(let k=3;k<=counts[i];k++){
   const price=17+cost[(i+k)%19]
   if(price<=best){best=price;chosen=k}
  }
  counts[i]=chosen;cost[i%19]=best
  if((i&524287)===0)progress(67+Math.floor((n-i)/n*14),'compress')
 }
 const out=new Uint8Array(Math.ceil(cost[0]/8))
 let p=0,bit=0,flag=0
 for(let i=0;i<n;){
  if(bit===0)flag=p++
  const k=counts[i]
  if(k===1){out[flag]|=1<<bit;out[p++]=src[i]}
  else{const x=positions[i];out[p++]=x;out[p++]=((x>>4)&240)|(k-3)}
  i+=k;bit=(bit+1)&7
 }
 check(p===7502658&&p===out.length)
 return out
}
function build(base,stream){
 const out=new Uint8Array(18606282),v=view(out)
 const patch=new Uint8Array(0x767ba0-0x40000).fill(255)
 view(patch).setUint32(0,stream.length,true);patch.set(stream,4)
 let sum=0
 for(let i=0;i<4+stream.length;i++)sum+=patch[i]
 view(patch).setUint16(4+stream.length,sum,true)
 let pos=318306
 out.set(base.subarray(17,17+pos));out.set(encoder.encode('3.10'),19)
 const hex=encoder.encode('0123456789ABCDEF')
 function pair(v){out[pos++]=hex[(v>>4)&15];out[pos++]=hex[v&15]}
 for(let i=0;i<patch.length;i+=32){
  let a=0x40000+i,crc=36+(a>>16)+((a>>8)&255)+(a&255)
  out[pos++]=83;out[pos++]=50;pair(36);pair(a>>16);pair(a>>8);pair(a)
  for(let j=i;j<i+32;j++){pair(patch[j]);crc+=patch[j]}
  pair(~crc);out[pos++]=13;out[pos++]=10
 }
 out.set(encoder.encode('S705A00000005A\r\n'),pos);pos+=16
 const tbl=new Uint16Array(256)
 for(let i=0;i<256;i++){
  let c=i<<8
  for(let j=0;j<8;j++)c=(c<<1)^((c&32768)?0x1021:0)
  tbl[i]=c
 }
 let crc=0
 for(let i=0;i<pos;i++)crc=((crc<<8)^tbl[(crc>>8)^out[i]])&65535
 check(crc===19756&&pos===out.length-2)
 v.setUint16(pos,crc,true)
 return out
}
const files=[null,null]
self.onmessage=async e=>{
 const {id,file,op}=e.data
 try{
  check(self.crypto?.subtle&&self.DecompressionStream,'support')
  if(op==='check'){
   files[id]=null
   files[id]=await extract(file,id)
   postMessage({id,valid:true});return
  }
  if(op==='reset'){files[id]=null;return}
  check(op==='build'&&files.every(Boolean))
  progress(3,'read')
  const a=mainImage(files[0],spec[0][3]);check(await hash(a)===spec[0][4])
  progress(12,'read')
  const m=mainImage(files[1],spec[1][3]);check(await hash(m)===spec[1][4])
  progress(22,'patch')
  const app=await apply(a,m)
  progress(25,'compress')
  const compressed=compress(app)
  progress(84,'package')
  check(await hash(compressed)==="895485209ef4fa1e4a1c1fc24e485ae3a36bd2516a2c2352b715cd19976bbcee")
  const output=build(files[0],compressed)
  progress(95,'verify');check(await hash(output)===expected)
  postMessage({ready:output.buffer},[output.buffer])
 }catch(err){
  postMessage({id,err:['multiple','wrong','hash','zip','size','support'].includes(err.message)?err.message:'internal'})
 }
}
