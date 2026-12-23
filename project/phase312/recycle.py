"""Exercise repeated playback handovers, handing freed slots back to the next load, without allocation failures."""
import json,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
import loop312 as L, check312 as D
H=D.H
labels=L.S['labels']
greg=L.S['greg']
def lookup(c,source,src):
 if source=='115':
  c.poke32(L.REC+0x78,0x11223344)
  c.poke32(L.REC+0x7c,src)
  c.poke32(L.REC+0x88,0)
  c.r[5],c.r[13],c.r[14]=0,L.ANA,L.REC
  L.run_until(c,0x08c00a90,0x08c00bda)
  assert c.peek32(L.ANA+0xfc)==0xfffffffe
  return c.peek32(L.ANA+0x104),c.peek32(L.ANA+0x128)
 addr,v=L.analysis(c,0,src)
 assert c.peek32(L.ANA+0x100)==0xfffffffe
 return addr,c.peek32(L.ANA+0x130)

def session(image,n):
 c=L.rig(image,True,True)
 src_free={L.G+0x10000*i for i in range(8)}
 cv_free={0xd000000+0x20000*i for i in range(8)}
 alive=set()
 peak=0;total=0
 def acquire(group):
  assert group
  p=min(group);group.remove(p);assert p not in alive;alive.add(p)
  return p
 def alloc(cc):
  assert 0<cc.r[4]<=0x20000
  cc.r[0]=acquire(cv_free)
 def release(cc):
  nonlocal total
  p=cc.r[4];assert p in alive,('duplicate or unrelated free',hex(p))
  alive.remove(p);total+=1
  (src_free if p<0xd000000 else cv_free).add(p)
 c.stubs[0x8c5289c]=alloc
 c.stubs[0x8c52942]=release
 prior=None
 first=L.ANA
 sizes=[64,127,241,192,320,480,512,256]
 for i in range(n):
  c.trace.clear();c.steps=0;c.writes.clear()
  src=acquire(src_free)
  L.ANA=first+0x1000*(i%3)
  count=sizes[i%len(sizes)]
  ts=L.grid(c,count,11800+(i*137)%5400,src)
  ptr,last=lookup(c,'arm',src)
  assert ptr in alive and last==ts[-1] and c.peek32(ptr+4)==count
  assert c.peek32(ptr+28+count*20)==0
  peak=max(peak,len(alive))
  c.poke32(L.S['new_ctx']+0x440,ptr)
  if prior is not None:c.call(D.U(image,greg['gfree_a_at']),(prior,))
  for j in range(2):
   c.call(labels['mirror_sync'],(),max_steps=500000)
   assert ptr in alive and src in alive and c.peek32(L.OLD+0x3a8)==src
  c.call(0x08cf9e88,(),pr=0x08cfc186)
  assert c.peek32(L.DECK+0x1854)==src
  assert c.peek32(greg['hdr'])==0 and c.peek32(greg['hdr']+4)==2*(i+1)
  prior=ptr
  if i%64==0:print(i,peak,total,flush=True)
 assert total==2*(n-2) and len(alive)==4
 return dict(loads=n,mirror_calls=2*n,source_slots=8,conversion_slots=8,peak_blocks=peak,retired_pairs=total//2,remaining_pairs=len(alive)//2,release_errors=0,wrong_grid=0,normal_allocations=True,synthetic_beats=sizes)
if __name__=='__main__':
 image=(P/'qa/arma/candidate_application.bin').read_bytes()
 assert H(image)==H(L.raw)
 report=dict(raw=H(image),hardware=False,fixture=H(Path(__file__).read_bytes()),session=session(image,320))
 print(report)
 (P/'recycle.json').write_text(json.dumps(report,indent=2))
