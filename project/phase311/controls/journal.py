"""Exercise UI pack and startup unpack on both alternating journal copies."""
from pathlib import Path
import sys, hashlib, random,json
here=Path(__file__).resolve().parent
lab=here.parents[1]/'phase311'
sys.path.insert(0,str(lab/'tagtests'))
from sh4emu import CPU
def h(b):return hashlib.sha256(b).hexdigest()
raw=(lab/'qa/arma/candidate_application.bin').read_bytes()
assert h(raw)=='cbc72831bc9e70b04723e7bbcc82744e40b2280c929d5b375de23d605e482b93'
cpu=CPU(bytearray(raw))
gate=0x91d0ff0
color=0x91c6000
auto=0x91c6030
buf=0xb707dd0
idx=0xe7341ec
def steps(pc,args,stop):
 cpu.r[15]=0x0fff0000
 for i,v in enumerate(args):cpu.r[4+i]=v
 cpu.pc=pc;cpu.trace.clear();cpu.steps=0
 for i in range(120):
  if cpu.pc==stop:return
  cpu.step()
 raise AssertionError((hex(pc),hex(cpu.pc)))
def read():return bytes(cpu.rb(buf+k) for k in range(80))
rng=random.Random(310)
row=bytearray(rng.randbytes(80))
for k,v in enumerate(row):cpu.wb(buf+k,v)
count=0
for n in range(2048):
 i=n&1
 a=40*i
 cpu.poke32(idx,i)
 for k in range(40):
  row[a+k]=rng.randrange(256)
  cpu.wb(buf+a+k,row[a+k])
 g,c=rng.randrange(2),rng.randrange(2)
 cpu.poke32(gate,g);cpu.poke32(color,c);cpu.poke32(auto,2)
 steps(0x8d69b92,(),0x8d69b9c)
 row[a+5]=(row[a+5]&127)|(g<<7)
 row[a+6]=(row[a+6]&127)|(c<<7)
 assert read()==row and cpu.peek32(idx)==i
 for at in (0,40):
  cpu.poke32(gate,7);cpu.poke32(color,7)
  steps(0x8d6a230,(buf+at,1),0x8d6a23c)
  assert (cpu.peek32(gate),cpu.peek32(color),cpu.peek32(auto))==(row[at+5]>>7,row[at+6]>>7,0)
  assert read()==row
  count+=1
 cpu.writes.clear()
r={'raw':h(raw),'script':h(Path(__file__).read_bytes()),'interpreter':h((lab/'tagtests/sh4emu.py').read_bytes()),'alternating_writes':2048,'both_record_reads':count,'seed':310,'passed':True,'hardware':False,'scope':'RAM before native writer and after native unpack. Random unrelated fields. No physical flash, no simulated brownout.'}
(here/'journal_report.json').write_text(json.dumps(r,indent=2))
print(r)
