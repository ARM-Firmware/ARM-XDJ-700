// Node 22+ · verify the actual worker from the built page, no device access.
const fs=require('node:fs'),cryptoNode=require('node:crypto'),assert=require('node:assert/strict')
const html=fs.readFileSync('index.html','utf8')
const script=html.match(/<script id="worker" type="text\/plain">([\s\S]+?)<\/script>/)[1]
const digest='34bde5aab82b36a1d3546d08cbf994558d8acedda92db195c33cd5fe3acfefb0'
let event
global.self=global
global.postMessage=d=>{event=d}
new Function(script)()
async function send(data){
 event=null
 await self.onmessage({data})
 return event
}
async function run(){
 const [, ,original,mk,reference]=process.argv
 assert(html.includes('<code>'+digest+'</code>'))
 assert.equal((await send({op:'build'})).err,'internal')
 assert.equal((await send({op:'check',id:0,file:new Blob(['tiny'])})).err,'size')
 assert.equal((await send({op:'check',id:0,file:new Blob(['PK\x03\x04truncated'])})).err,'zip')
 assert.equal((await send({op:'check',id:1,file:new Blob([new Uint8Array(25396389)])})).err,'hash')
 console.log('Invalid inputs rejected')
 if(!original&&!mk){console.log('Full build skipped. Supply two local official files to verify output.');return}
 for(const [id,path] of [original,mk].entries()){
  const result=await send({op:'check',id,file:new Blob([fs.readFileSync(path)])})
  assert(result.valid,JSON.stringify(result))
 }
 const output=await send({op:'build'})
 assert(output.ready,output.err)
 const data=Buffer.from(output.ready)
 assert.equal(data.length,18606282)
 assert.equal(cryptoNode.createHash('sha256').update(data).digest('hex'),digest)
 if(reference)assert(data.equals(fs.readFileSync(reference)))
 console.log('ARM MAIN 3.10 TEST verified',data.length,digest)
}
run().catch(e=>{console.error(e);process.exitCode=1})
