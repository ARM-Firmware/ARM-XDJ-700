"""Regression probes on the installed SH4 code. Synthetic media, virtual clock, no audio.
Layout and control cases adapted from 700EVO v1.0.2 verify_transplant.py, GPL-3.0.
"""
from check312 import prior,raw,H,app,P,js,struct,itertools
from xdjtools.sh4emu import CPU_routeb as CPU
MASK=0xffffffff
S=js(app.parent/'candidate_application.bin.syms.json')
SP=0x0c7f0000
G=0xc900000
REC=0xc800000
ANA=0xc810000
OLD=0x9d24340
DECK=0xa8bcdfc
PUB=0xc0ce408
ST=0x80f9fb4
def rig(image,allocate=False,pool=True):
 c=CPU(bytearray(image))
 c.r[15]=SP
 c.sr=0x50000000
 def zero(x):x.r[0]=0
 def malloc(x):
  x.r[0]=x.heap if allocate else 0
  x.heap+=0x20000
 c.heap=0xd000000
 for site in [0x08dff1d0,0x08dff264,0x8cfc160,0x8cfc186,0x08c52942]:c.stubs[site]=zero
 c.stubs[0x8c5289c]=malloc
 c.poke32(S['grid_pool']['word'],0xe010010 if pool else 0)
 for off in range(0,40,4):c.poke32(S['grid_cache']+off,0)
 return c
def grid(c,n,bpm,src=G):
 ts=[5000+(i*6000000+bpm//2)//bpm for i in range(n)]
 for k,w in enumerate((0x80000,n,n*16,1,src+20)):c.poke32(src+4*k,w)
 for i,t in enumerate(ts):
  for k,w in enumerate((bpm<<16|(i%4+1),t,MASK,MASK)):c.poke32(src+20+16*i+4*k,w)
 return ts
def analysis(c,offset,src=G):
 c.r[15]=SP
 c.poke32(REC+0x78,0x11223344);c.poke32(REC+0x7c,src);c.poke32(REC+0x88,offset&MASK)
 c.r[1],c.r[4],c.r[6],c.r[7],c.r[13],c.r[14]=0,MASK,0x104,0,ANA,REC
 c.writes.clear()
 c.call(0x801c8de,(),max_steps=1000000,pr=0x801ca4a)
 assert not any(src<=a<src+0x10000 or REC<=a<REC+0x100 for a,n,v in c.writes)
 assert c.r[15]==SP
 return c.peek32(ANA+0x108),c.peek32(ANA+0x110)
def run_until(c,start,end):
 c.pc=start;c.steps=0;c.trace.clear()
 while c.pc!=end:
  assert c.steps<20000,(hex(start),hex(c.pc))
  c.step()
def publish(c,v):
 # The scheduler/DSP handoff is simulated: inject analysis +0x110 at core +0x44c.
 # Execute the shipped mirror word table, original deck status publisher and waveform refresh.
 c.poke32(S['new_ctx']+0x44c,v)
 c.poke32(OLD+0x3a8,G)
 c.poke32(OLD+0x3b4,0x5454)
 run_until(c,0x8051174,0x8051188)
 assert c.peek32(OLD+0x3b4)==v
 c.call(0x08cf9e88,(),pr=0x08cfc186)
 assert c.peek32(DECK+0x1854)==G and c.peek32(DECK+0x1850)&65535==v&65535
 c.call(0x08dc7e28,(),pr=0x08cfc186)
 assert c.peek32(PUB+28)==1 and c.peek32(PUB+24)&65535==v&65535
def local(c,pos,idx,bpm):
 # native phase converter called by Type 2
 d=0xc840000
 c.poke32(d+8,idx%4+1)
 for i,v in enumerate([idx,d+8,G]):c.poke32(SP+i*4,v)
 c.call(0x8d4e214,(d,d+4,bpm,pos))
 return c.peek32(d),c.peek32(d+4)
def media(image):
 cases=lost=0
 for alloc,pool in [(False,False),(False,True),(True,True)]:
  c=rig(image,alloc,pool)
  for n in (1,5,160):
   src=G+n*0x1000
   ts=grid(c,n,14300,src)
   for o in (0,-100,280,0xff9c,530,32767,-32768,0):
    if (image is raw or image is prior) and not alloc:
     c=rig(image,False,pool);ts=grid(c,n,14300,src)
    addr,z=analysis(c,o,src)
    if alloc:assert 0xd000000<=addr<c.heap,hex(addr)
    else:assert addr in [S['grid_buf'][0],0xe010010] and (pool or addr==S['grid_buf'][0])
    assert c.peek32(addr+4)==n
    for i,t in enumerate(ts):
     assert c.peek32(addr+0x20+i*20)==t and c.peek32(addr+0x1c+i*20)==(14300<<16|(i%4+1))
    want=((o&65535)^32768)-32768
    if z!=want&MASK:lost+=1
    cases+=1
  for src in [0,0xc980000]:
   if src:grid(c,0,12500,src)
   c.r[14]=REC;c.poke32(REC+0x7c,src);c.poke32(REC+0x88,101)
   c.writes.clear()
   c.call(0x801c7c8,(),max_steps=120000)
   assert c.r[0]==src and c.r[5]==src and not any(src<=a<src+256 or REC<=a<REC+256 for a,_,_ in c.writes)
 return dict(cases=cases,offset_errors=lost,refused_or_absent=6)
def exit_sequences(image):
 events=bad=0;worst=0
 for bpm in (12000,13743,14300,14999):
  c=rig(image);ts=grid(c,192,bpm)
  for off in (-85,-17,0,12,100):
   if (image is raw or image is prior):c=rig(image);ts=grid(c,192,bpm)
   addr,v=analysis(c,off);publish(c,v)
   wave=((c.peek32(PUB+24)&65535)^32768)-32768
   for length in (16,32,64):
    start=16
    # Position trace supplied by test. Two turns and exits at both the
    # boundary and inside the loop, then 3 later beats; no audio simulated.
    for index in (start,start+length-1,start,start+length-1,start+length,start+length+1,start+length+2,start+length+3,start+5,start+6):
     base=index&~3
     for extra in (0,1,27):
      pos=ts[index]+off+extra
      bar,elapsed=local(c,pos,index,bpm)
      assert bar==ts[base+4]-ts[base],(bar,ts[base+4]-ts[base])
      want=pos-(ts[base]+off)
      err=(elapsed-want+bar//2)%bar-bar//2
      worst=max(worst,abs(err),abs(wave-off))
      if err or wave!=off:bad+=1
      events+=1
 return dict(positions=events,joint_errors=bad,largest_ms=worst)
def deck(image):
 c=rig(image)
 wrong=0
 for off in (-32768,-101,-1,0,100,32767):
  c.poke32(DECK+0x162c,0x55);c.poke32(DECK+0x1640,off&MASK)
  c.r[3]=0;c.r[15]=SP
  run_until(c,0x8004a88,0x8004aa0)
  wrong+=c.r[1]!=(off&MASK)
 other=0
 for start,end in [(0x8034a4c,0x8034a5a),(0x802d910,0x802d91a)]:
  c.r[1]=DECK;c.r[9]=REC;c.r[0]=4;c.r[5]=0;c.r[12]=0
  c.poke32(DECK+0x1854,G);c.poke32(DECK+0x187c,0xfeedabcd)
  run_until(c,start,end)
  other+=c.peek32(DECK+0x1854)!=0 or c.peek32(DECK+0x187c)!=0xfeedabcd
 return dict(db_confirm_errors=wrong,load_pointer_errors=other)
def remote(image):
 c=rig(image)
 cases=bad=worst=0
 for length,bpm,dt,base in itertools.product((16,32,64),(9000,12000,13700,14300,15000),(16,17,20,33,34,50,53,70),(1000,0xfffffa01)):
  bar=(24000000+bpm//2)//bpm
  for delta in [0,1,dt//2,dt-1,bar-1,bar,bar+1]:
   # Simulate one missing precise status and no new beat at the boundary.
   anchor=(base+(length//4-1)*bar)&MASK
   now=(anchor+bar+delta)&MASK
   c.poke32(ST+16,anchor);c.r[8]=now;c.r[10]=c.r[13]=ST;c.r[14]=bar
   c.writes.clear()
   run_until(c,0x80f9e70,0x80f9d0a)
   assert all(a==ST+16 or SP-256<=a<SP for a,n,v in c.writes)
   error=(c.r[0]-delta+bar//2)%bar-bar//2
   worst=max(worst,abs(error));bad+=bool(error);cases+=1
 return dict(samples=cases,errors=bad,largest_ms=worst)
def continuity(image):
 # Feed the actual status selector and smoothing paths, including the first
 # precise sample after a gap.  No discontinuities are assumed in the input.
 c=rig(image);frames=bad=relock=precise_only=0
 for length,bar,seed,blind in itertools.product((32,64),(2000,1678),(1000,0xfffffff0),(False,True)):
  c.poke32(ST+56,0);c.poke32(ST+40,0);c.poke32(ST+24,0)
  for j in range(-4,10):
   el=(j*33+11)%bar
   now=(seed+(length//4)*bar+j*33+11)&MASK
   c.r[3]=el;c.r[8]=now;c.r[9]=1;c.r[12]=4 if j<0 else 3;c.r[14]=bar
   c.poke32(SP+28,5 if blind and -1<=j<=1 else 3)
   c.poke32(SP+56,0);c.poke32(SP+48,8);c.poke32(SP+32,el*4//bar)
   run_until(c,0x80f9cc0,0x80f9b72)
   error=c.peek32(ST+60)!=el
   frames+=1;bad+=error
   if not blind:precise_only+=error
   if j>=2:relock+=error
 return dict(frames=frames,errors=bad,uninterrupted_errors=precise_only,after_reacquisition=relock)
def check():
 result={'hardware':False,'raw':H(raw),'base':H(prior),'simulated':'record input, core handoff, loop cursors, missing LINK status, allocator and locks; no DSP or physical key','observed':'SH4 grid conversion, cache, analysis, status mirror, native phase calculation, waveform offset, DB confirmation, grid clear and Type 2 coast'}
 for fn in (media,deck,remote,exit_sequences,continuity):
  result[fn.__name__]=t={}
  for k,v in [('308',(P.parent/'phase309/safe/candidate_application.bin').read_bytes()),('309',(P.parent/'phase310/safe/candidate_application.bin').read_bytes()),('310',(P.parent/'phase311/safe/candidate_application.bin').read_bytes()),('311',prior),('312',raw)]:
   t[k]=fn(v);print(fn.__name__,k,t[k],flush=True)
 assert result['media']['308']['offset_errors']>0 and result['media']['309']['offset_errors']==0
 assert result['deck']['308']['load_pointer_errors']==2 and result['deck']['308']['db_confirm_errors']>0 and not any(result['deck']['309'].values())
 assert result['remote']['308']['errors']>0 and result['remote']['309']['errors']==0
 assert result['exit_sequences']['308']['joint_errors']>0 and result['exit_sequences']['309']['joint_errors']==0
 assert result['continuity']['308']['errors']>0 and result['continuity']['309']['errors']==0
 assert not result['continuity']['308']['uninterrupted_errors']
 for name in ['media','deck','remote','exit_sequences','continuity']:assert result[name]['309']==result[name]['310']==result[name]['311']==result[name]['312']
 (P/'qa/loop312.json').write_text(__import__('json').dumps(result,indent=2))
if __name__=='__main__':check()
