"""Differential SH4 conversion test. No physical device access."""
from pathlib import Path
import json, random, sys, hashlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'tagtests'))
from sh4emu import CPU_routeb as CPU
H=lambda b:hashlib.sha256(b).hexdigest()
prior=(P/'safe/candidate_application.bin').read_bytes()
raw=(P/'qa/arma/candidate_application.bin').read_bytes()
assert __debug__ and H(raw)=='03f0f277eef9538448f154e9d9d8ae0f9f0f770f330b557b90e68745d6c8f71c'
assert H(prior)=='cbc72831bc9e70b04723e7bbcc82744e40b2280c929d5b375de23d605e482b93'
reg=0x8c1b910
sp=0xc7f0000
src=0xc900000
rng=random.Random(312)
chips=[CPU(bytearray(blob)) for blob in (prior,raw)]
def trial(c,regs,n,words,dest):
 for a in range(reg,reg+32,4):c.poke32(a,0)
 c.r[:]=regs
 c.sr=0x50000000
 c.poke32(dest-4,0x821356aa)
 c.poke32(dest+48+n*20,0xaacddabe)
 alloc=[]
 def block(cpu):
  alloc.append(cpu.r[4]);cpu.r[0]=dest
 c.stubs[0x8c5289c]=block
 for i,v in enumerate([0x80000,n,n*16,1,src+20]+words):c.poke32(src+4*i,v)
 c.writes.clear()
 assert c.call(0x8051624,(src,),max_steps=1400000)==dest
 assert c.r[15]==sp and c.r[4]==src and c.r[1:4]==regs[1:4] and c.r[5:]==regs[5:]
 assert alloc==[48+n*20]
 assert c.peek32(dest-4)==0x821356aa and c.peek32(dest+48+n*20)==0xaacddabe
 payload=[q for i in range(n) for q in words[4*i:4*i+4]+[0]]+[0]*5
 assert all(c.peek32(dest+28+4*j)==v for j,v in enumerate(payload))
 assert not any(src<=a<src+20+16*n for a,size,v in c.writes)
 return (c.r[:],c.sr,c.fpscr,c.T,c.pr,c.writes[:]),c.steps
def check():
 sizes=list(range(1,129))+[255,256,257,511,512,1023,2045,2046,4095,4096,4097,5000]
 for i,n in enumerate(sizes):
  regs=[rng.getrandbits(32) for _ in range(15)]+[sp]
  words=[rng.getrandbits(32) for _ in range(4*n)]
  words[:4]=[0,0xffffffff,0x80000000,0x7fffffff]
  dst=0xd000000+(i%8)*4
  (a,na),(b,nb)=[trial(c,regs,n,words,dst) for c in chips]
  assert a==b,(n,'register or memory mismatch')
  assert na-nb==5*n-1
 d=dict(raw=H(raw),base=H(prior),fixture=H(Path(__file__).read_bytes()),interpreter=H((P/'tagtests/sh4emu.py').read_bytes()),cases=len(sizes),seed=312,beats=sum(sizes),sizes=sizes,same_registers=True,same_writes=True,same_payload=True,passed=True,hardware=False)
 (P/'qa/abi312.json').write_text(json.dumps(d,indent=2))
 print(len(sizes),sum(sizes),'ok')
if __name__=='__main__':check()
