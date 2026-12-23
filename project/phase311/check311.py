"""Check the exact changed bytes, then run the installed LCD interrupt and GUI timing in a SH4 interpreter."""
from regress import *
import struct,itertools
sys.path.insert(0,str(X/'lib'))
from xdjtools.sh4emu import CPU_tweaks as CPU
prior=(P/'safe/candidate_application.bin').read_bytes()
SP=0x0fff0000
IRQ=0x8d78afa
FLAG=0xe734434
COOL=0x91c5c40
LCD=0xfe940478
STATUS=0xfe940468
def new(b):
 c=CPU(bytearray(b));c.r[15]=SP
 for j in range(8,15):c.r[j]=0xc05e0000+j
 return c
def until(c,pc,end):
 c.pc=pc;c.steps=0;c.trace.clear()
 while c.pc!=end:
  assert c.steps<1600,hex(c.pc)
  c.step()
def period(c):
 until(c,0x8d78f0e,0x8d78f14)
 n=c.peek32(SP-4);c.r[15]=SP
 return n
def delay(c,n,start,cost):
 c.poke32(SP+4,(start+cost)&0xffffffff);c.poke32(SP+12,n)
 c.r[13]=start;c.r[14]=0xffe7ffff;c.r[11]=0x8e0335c;c.fpscr=0x00180001
 waits=[]
 c.stubs[c.r[11]]=lambda cc:waits.append(cc.r[4])
 until(c,0x8d790a8,0x8d790c4)
 assert c.r[15]==SP and not c.fpscr&0x00180000 and waits==([n-cost] if cost<n else [])
def credit(c):
 seen=[]
 c.stubs[0x8d2027c]=lambda cc:seen.append(cc.r[4])
 until(c,0x8db6978,0x8db6988)
 return seen
def one(c,status,request,word):
 c.poke32(FLAG,request);c.poke32(STATUS,status);c.poke32(LCD,word)
 c.writes.clear()
 keep=(c.r[8:].copy(),c.fpscr)
 c.call(IRQ,())
 assert (c.r[8:],c.fpscr)==keep and c.r[15]==SP
 return c.peek32(STATUS),c.peek32(FLAG),c.peek32(LCD),c.peek32(COOL)
def display():
 runs=0
 control=(P.parent/'phase309/safe/candidate_application.bin').read_bytes()
 assert H(control)=='136f8a10d9e83295a6f013a840718abfd145b4a3bb8e57566daeabfb7c9c5f9a'
 for data,ms in ((control,50),(raw,33)):
  c=new(data);assert period(c)==ms and credit(c)==[ms]
  for t,cost in itertools.product((0,1000,0xfffffff0),(list(range(130))+[200,500,5000])):
   delay(c,ms,t,cost);runs+=1
  for factory in (0,25,48,70):
   for cost in (0,10,35,60,90):delay(c,factory,1000,cost)
 a,b=new(control),new(raw)
 assert b.peek32(COOL)==0
 irqs=0
 for status,req,register,blocked in itertools.product(range(0x400,0x410),(0,1,2,0xffffffff),(0,2,0xd705,0xf00f3007),(0,1,0xdeadbeef)):
  b.poke32(COOL,blocked)
  native=one(a,status,req,register)[:3]
  trial=one(b,status,req,register)
  active=bool(status&4)
  flip=active and req==1 and not blocked
  expect=(status&~4,0 if flip else req,register^(2 if flip else 0),int(flip) if active else blocked)
  assert trial==expect and (trial[:3]==native or (blocked and active and req==1))
  irqs+=1
 # Use the actual flip-request routine and ISR with simulated LCD edges.
 def run(c,steps,spacing,render):
  c.poke32(COOL,0);c.poke32(FLAG,0)
  next_at=1;seen=[];due=None;address=0
  for tick in range(1,steps+1):
   if tick==next_at:
    assert not c.peek32(FLAG) and due==None
    address=0xe780000+0xbb800*(len(seen)&1)
    c.call(0x8d78b48,(address,));due=tick
    assert c.peek32(FLAG)==1 and c.peek32(0xfe942430)==address
   result=one(c,0x404,c.peek32(FLAG),c.peek32(LCD))
   if due!=None and (not seen or tick-seen[-1]>=spacing):
    assert not result[1] and c.peek32(0xfe942430)==address
    seen.append(tick);due=None
    next_at=tick+render[len(seen)%len(render)]
   else:assert bool(result[1])==(due!=None)
  return len(seen)
 short=run(b,600,2,[1]);late=run(b,600,2,[1,3,2,5,1,2,4]);original=run(a,600,1,[3])
 assert (short,original)==(300,200) and 0<late<300
 return dict(wait_checks=runs,factory_checks=40,interrupt_matrix=irqs,simulated_refreshes=600,assumed_hz=60,ready_311=short,ready_308_at_50ms=original,mixed_311=late,mixed_intervals=[1,3,2,5,1,2,4],physical_rate_measured=False)
def h(d,a):return struct.unpack_from('<H',d,a-B)[0]
def trace(d):
 c=CPU(bytearray(d))
 d1={}
 for site,end in ((0x8dbdc12,0x8dbdc30),(0x8dbded6,0x8dbdef4),(0x8dbe3b2,0x8dbe3d2)):
  for mode,sign,scratch in itertools.product(range(24),[0,1],[0,1,0x88aa,0xffffffff]):
   c.r=[(0x8018c001+i*77)^scratch for i in range(16)]
   c.r[1 if site!=0x8dbe3b2 else 13]=mode
   c.r[2]=scratch
   c.T=sign
   c.pc=site;c.writes.clear();c.trace.clear()
   n=0
   while c.pc!=end:
    assert site<=c.pc<end and n<20,hex(c.pc)
    c.step();n+=1
   assert not c.writes
   if site==0x8dbe3b2:assert c.r[5]==scratch
   d1[site,mode,sign,scratch]=c.r[:],n
 return d1
def browser():
 prev=P.parent/'phase308'
 assert raw[0x12a1c3e:0x12a1c5e]==bytes.fromhex('1060048807892f8805895a8803895b8801896088588b158501e20d6126315389')
 probes=0
 for data,types in [(prior,{4,47,90,91,96}),(raw,{4,47,90,91,96})]:
  c=CPU(bytearray(data))
  for kind,src in itertools.product(range(256),[0,1,2,3,255,256,32768,65535]):
   c.r=list(range(16));c.r[1]=0xa310008;c.r[4]=0xa310114
   c.poke32(0xa310008,0x43210000|kind)
   c.poke32(0xa310010,src<<16)
   c.pc=0x92a1c3e;c.writes.clear();c.trace.clear()
   for _ in range(20):
    if c.pc in (0x92a1c5e,0x92a1d06):break
    c.step()
   assert not c.writes and c.pc==(0x92a1c5e if kind in types and src<=1 else 0x92a1d06),(hex(c.pc),kind,src)
   assert c.r[4]==0xa310114 and c.r[5:]==list(range(5,16))
   probes+=1
 assert not any(i.encode('utf-16le') in raw for i in ('TYPE 3','STACKED','BROWSER PREVIEW','60 FPS'))
 for d,x,s in [(prior,16,'3.10'),(raw,16,'3.11')]:
  assert d[0x11c471c:0x11c4738].decode('utf-16le')=='MAIN '+s+' TEST'
  assert [h(d,n) for n in (0x91be886,0x91be888,0x91be88a,0x91be890,0x91bf368,0x91bf36e,0x91bf370)]==[0xe100|x,0x8900,0xe174,0x1f17,0xe047,0x7800|(-x&255),0x3806]
  assert h(d,0x91be90e)==232 and U(d,0x91be920)==0x400048
  assert U(d,0x91be928)==0x8c2d510 and h(d,0x91bf42a)==263 and h(d,0x91bf42c)==503
  assert U(d,js(prev/'qa/arma/gate_final.json')['GATE_ENG'])==1
 left=trace(prior);right=trace(raw)
 assert len(left)==576 and left==right
 return len(left),probes
def independent():
 protect()
 for n,d in js(P/'protected.json').items():
  k=Path(n);k=k if k.is_absolute() else P.parents[1]/k
  assert H(k.read_bytes())==d,n
 assert H(prior)=='1cc7e13875dbc1f5599e9abcb46caabbb2ae6cc2e907e7df12d666778f625a28'
 assert raw==(P/'qa/armb/candidate_application.bin').read_bytes() and len(raw)==len(prior)
 assert (app.parent/'measure.lzss').read_bytes()==(P/'qa/armb/measure.lzss').read_bytes()
 assert H(raw)==js(app.parent/'LAB.json')['app']
 assert H(raw)=='cbc72831bc9e70b04723e7bbcc82744e40b2280c929d5b375de23d605e482b93'
 areas={0x91c472c:'3100',0x801c7c8:'01d02b4009000900',0x801c7d0:'20591c09',0x801c912:'0900',0x8051790:'ffff0000ffff0000',0x80516ce:'01d02b400900b4591c09',0x80517b4:'b0591c09',0x8051822:'01d02b400900c85a1c09'+'0900'*10,0x80518ac:'285a1c09',0x8051998:'645a1c09',0x91bf3f8:'0be5'}
 for a,n,d in [(0x91c5920,480,'15a7a6337abe8dce23c13dcfd263708dac188782d67a15e9a1d61413a8946439'),(0x91bf0c8,12,'5d91d5b37225e259530bf9d812619aa6c431a8467a38d851b3c12049f7a5f914'),(0x91bf400,12,'89fd5fcac0c860a5bc4332855b77a32371fe0990b82a88416df79b1b04c9064c'),(0x91c5210,120,'6bebe019cc5176cd8f35129ad9700b6b068f92c0660d36e8d2c6e8c76c3de5dd')]:
  data=raw[a-B:a-B+n]
  assert H(data)==d
  if n>12:assert prior[a-B:a-B+n]==b'\xff'*n
  areas[a]=data.hex()
 assert len(areas)==15
 reference=bytearray(prior)
 for a,v in areas.items():reference[a-B:a-B+len(v)//2]=bytes.fromhex(v)
 assert reference==raw
 assert all(U(raw,x)==y for x,y in [(0x8d78c44,FLAG),(0x8d79164,FLAG),(0x8db6b5c,0x8d2027c),(0x8dd23f4,0x91c5400),(0x91c4718,24)])
 assert raw[0x11c5400:0x11c5914]==prior[0x11c5400:0x11c5914] and raw[0x1300000:]==prior[0x1300000:]
 n=int(np.sum(np.frombuffer(raw,'u1')!=np.frombuffer(prior,'u1')))
 pairs,probes=browser()
 report=dict(branch_pairs=pairs,filter_probes=probes,raw=H(raw),base=H(prior),changed_bytes=n,areas={hex(a):v for a,v in areas.items()},stream=H((app.parent/'measure.lzss').read_bytes()),app_size_delta=0,unapproved_changes=0,display=display(),hardware=False)
 (P/'qa/audit311.json').write_text(json.dumps(report,indent=2))
 print(report['display'])
if __name__=='__main__':independent()
