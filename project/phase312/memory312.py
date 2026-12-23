"""Exercise native memory failure exits with bounded SH4 execution."""
import json,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'tagtests'))
import verify_anlzfix as vx
h=lambda b:hashlib.sha256(b).hexdigest()
raw=(P/'qa/arma/candidate_application.bin').read_bytes()
prior=(P/'safe/candidate_application.bin').read_bytes()
def low(c):
 return [w for w in c.writes if w[0]<0x10000]
def rollback(n,ext):
 C=vx.Cache(raw)
 for k in range(n):
  assert C.get(k+1,'DAT')==(0x1000,True)
 before=C.entries()
 c=C.rig.c
 c.stubs[vx.MALLOC]=lambda c:vx.setattr_r0(c,0)
 for _ in range(3):
  value,keep=C.get(11,ext)
  assert keep and value==0,(value,keep,n,ext)
  assert not low(c),low(c)[:3]
  assert C.entries()==before[int(n==4):],(C.entries(),before)
  assert c.peek32(vx.CACHE+0x468+4*min(n,3))==0
  freed=[a for a in C.freed if a]
  assert len(freed)==len(set(freed)) and vx.CACHE+vx.WOFF not in freed
  owned=C.owned()
  assert all(len(v)==1 for v in owned.values())
  assert set(owned)==set(C.bufs)-set(freed),(owned,C.bufs,freed)
 c.stubs[vx.MALLOC]=C.s_malloc
 assert C.get(11,ext)==(0x1000,True)
 assert len(C.entries())==min(n+1,4) and all(C.entries())
 assert C.reads[-1][-1] and not low(c)
def walk(img,kind,ptr):
 c=vx.Rig(img).c
 sp=vx.SP0
 mem=0x0c200000
 c.r[15]=sp
 if kind=='menu':
  c.pc=0x8b74304
  c.r[10]=mem+32
  c.poke32(sp,0xffe7ffff)
  alloc,target=0x8ba48a2,0x8b725f4 if ptr else 0x8b74414
 else:
  c.pc=0x8d0320c
  c.r[10]=0
  c.r[13]=mem
  c.r[4]=72
  c.poke32(sp+156,mem+8)
  c.poke32(sp+160,mem+12)
  alloc,target=0x8c5289c,0x8d03230 if ptr else 0x8d033b2
 for off in (0,8,12,32):c.poke32(mem+off,0x5555)
 calls=[]
 def reserve(cpu):
  calls.append(cpu.r[4])
  vx.setattr_r0(cpu,ptr)
 def clear(cpu):
  assert ptr and cpu.r[4]==ptr
  calls.append('clear')
  vx.setattr_r0(cpu,ptr)
 c.stubs[alloc]=reserve
 c.stubs[0x8e1d954]=clear
 for _ in range(300):
  if c.pc==target:break
  c.step()
 assert c.pc==target,(hex(c.pc),kind)
 assert calls and not low(c)
 if kind=='menu':
  assert calls==[72] and c.peek32(mem+32)==(0x5555 if ptr else 0),(calls,c.peek32(mem+32))
  if ptr:assert c.r[5]==ptr
  else:assert c.r[0]==0
 elif ptr:
  assert calls==[76,'clear'] and c.peek32(mem+8)==ptr,(calls,c.peek32(mem+8))
 else:
  assert calls==[76] and c.r[0]==0xffffffff and c.peek32(mem+8)==c.peek32(mem+12)==0,(calls,c.r[0],c.peek32(mem+8),c.peek32(mem+12))
 # Compare arguments, retained state and stores. r9 holds the relocated
 # memset target on the tag path. Direct JS[R] stubs bypass PR in this emulator.
 return (calls,c.r[4:9],c.r[10:16],c.fpscr,[(a,n,v) for a,n,v in c.writes if a<sp])
if __name__=='__main__':
 for kind in ('tag','menu'):
  walk(raw,kind,0)
  assert walk(raw,kind,0x0c300000)==walk(prior,kind,0x0c300000)
  print(kind,'normal and no memory OK',flush=True)
 for ext in vx.EXTW:
  for n in range(5):rollback(n,ext)
  print(ext,'recovery OK',flush=True)
 report=dict(raw=h(raw),base=h(prior),fixture=h(Path(__file__).read_bytes()),rollback_cases=15,failed_inserts=45,retries=15,guard_cases=4,hardware=False,passed=True)
 (P/'qa/memory312.json').write_text(json.dumps(report,indent=2))
 print(report)
