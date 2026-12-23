"""Instrument data ownership across same-ID tracks on distinct sources and allocation pressure.
Uses the actual extracted 3.12 SH4 cache path and the 700EVO-based local tag fixtures.
File bodies, heap addresses, track identity, I/O and CPU are simulated.
"""
from pathlib import Path
import sys,hashlib,json,random
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'tagtests'))
import verify_anlzfix as vx
rawsha='03f0f277eef9538448f154e9d9d8ae0f9f0f770f330b557b90e68745d6c8f71c'
def sha(data):return hashlib.sha256(data).hexdigest()
class Session(vx.Cache):
 def __init__(self,img):
  super().__init__(img)
  self.live=set()
  self.created=0;self.releases=0;self.pressure=0;self.maximum=0;self.hits=0
  self.new_records=0;self.record_live=set();self.evictions=0
  self.domain=0
  self.reject=False;self.denied=False
  self.count=0;self.retries=0
  self.rig.c.stubs[vx.IDF1]=lambda cpu:vx.setattr_r0(cpu,0x10000 | (self.domain<<8) | 2)
 def s_malloc(self,c):
  if self.reject:
   self.denied=True;self.pressure+=1
   vx.setattr_r0(c,0)
   return
  super().s_malloc(c)
  self.record_live.add(c.r[0]);self.new_records+=1
 def s_load(self,c):
  ptr=self.heap
  super().s_load(c)
  self.created+=1
  assert ptr not in self.live
  self.live.add(ptr)
 def s_free(self,c):
  p=c.r[4]
  if p:
   if p in self.live:self.live.remove(p);self.releases+=1
   elif p in self.record_live:self.record_live.remove(p);self.evictions+=1
   else:raise AssertionError(('release',self.count,hex(p)))
  super().s_free(c)
 def request(self,domain,trk,ext,reject=False):
  self.count+=1
  self.domain=domain;self.denied=False;self.reject=reject
  c=self.rig.c
  c.trace.clear();c.steps=0
  prior=self.created
  ret,keep=super().get(64*domain+trk,ext)
  assert keep
  assert not any(a<0x10000 for a,_,_ in c.writes)
  if self.created==prior:self.hits+=1
  self.maximum=max(self.maximum,len(self.live))
  assert len(self.entries())<=4 and set(self.entries())==self.record_live
  own=self.owned()
  assert set(own)==self.live and all(len(v)==1 for v in own.values()),('ownership', self.count, self.live,set(own))
  assert len(self.live)<=3*len(self.entries())
  if self.denied:
   assert ret==0
   self.retries+=1
   self.request(domain,trk,ext)
  else:
   assert ret==0x1000 and self.reads[-1]==(domain*64+trk,ext,True,True),(self.count,self.reads[-1],ret,domain,trk,ext)
 def report(self):
  return {k:v for k,v in vars(self).items() if type(v) is int}|{'owned_tags':len(self.live),'owned_records':len(self.record_live)}
def run(cycles):
 img=(P/'qa/arma/candidate_application.bin').read_bytes()
 assert sha(img)==rawsha
 sessions=[Session(img),Session(img)]
 for s in sessions:
  # identical track id and slot number, different source player number.
  s.rig.c.stubs[vx.IDF0]=lambda cpu:vx.setattr_r0(cpu,cpu.peek32(cpu.r[4]) & 63 | 0x1000)
 rng=random.Random(310)
 exts=('2EX','EXT','2EX','EXT','DAT','2EX')
 for cycle in range(cycles):
  ident=1+cycle%11
  for x in range(6):
   for deck in [0,1]:
    s=sessions[deck]
    domain=1+((x+cycle+deck)&1)
    trk=ident if x!=4 or cycle%3 else rng.randrange(1,12)
    ext=exts[(x+cycle+deck)%6]
    s.request(domain,trk,ext,reject=(x==0 and cycle%7==3 or cycle%23==7 and x==2))
  if cycle%16==0:print(cycle,[s.report() for s in sessions],flush=True)
 # The alternating sequence often evicts an entry before the third extension.
 # Deliberately fill all 12 slots and trigger a failed fifth insertion.
 for s in sessions:
  for track in (20,21):
   for domain in (1,2):
    for extension in ('DAT','2EX','EXT'):s.request(domain,track,extension)
  assert s.maximum==len(s.live)==12
  for domain in (1,2):s.request(domain,22,'DAT',reject=True)
  assert s.count==cycles*6+14+s.retries
  assert s.retries>0 and s.maximum==12 and s.new_records==s.evictions+len(s.record_live)
  assert s.created==s.releases+len(s.live)
 report=dict(raw=rawsha,simulated=True,cycles=cycles,seed=310,completed_requests=cycles*12+28,instances=[s.report() for s in sessions],same_id_distinct_sources=True,failed=0,hardware=False)
 print(report)
 (P/'media_live.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':run(192)
