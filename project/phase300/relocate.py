"""Re-assemble the EVO colour, pad, Gate and marker layers at their final addresses.
An independent pre/post comparison accepts only the new absolute addresses.
"""
from arm_base import *
import numpy as np
OLD=0x080f6000
STOP=0x080fc000
NEW=0x091c6000
DELTA=NEW-OLD
PADS=0x9289000
LIMIT=0x9300000
def mapped(v):
 return v+DELTA if OLD<=(v&0x1fffffff)<STOP and v>>29 in (0,4,5) else v
def translate(file,dest,subs):
 text=file.read_text(encoding='utf-8')
 for old,new in subs:
  assert old in text,old
  text=text.replace(old,new)
 dest.write_text(text,encoding='utf-8')
def assemble():
 # The hc4 flow uses this block before ARM finalizes its own tables.
 t=bytearray(S.read_bytes());t+=b'\xff'*(0x11cc000-len(t))
 f('padded').write_bytes(t)
 translate(TW/'build_hotcue.py',TW/'arm_color.py',[('AREA = 0x080f6000','AREA = 0x091c6000'),('AREA_END = 0x080fbf00','AREA_END = 0x091cbf00')])
 translate(HC/'build_hc4.py',HC/'arm_hc4.py',[('0x080fa000','0x091ca000'),('0x080fc000','0x091cc000'),('0x080f6000','0x091c6000'),('len(app) == 0x091bd788','len(app) == 0x091cc000')])
 translate(TW/'build_markers.py',TW/'arm_markers.py',[('0x080f6000','0x091c6000'),('0x080fa000','0x091ca000')])
 run(TW/'arm_color.py',f('padded'),f('acolor'),**hcenv)
 run(HC/'arm_hc4.py',f('acolor'),K,f('ahc4'),HC4_OVERVIEW=0)
 run(TW/'arm_markers.py',f('ahc4'),f('amarkers'),K,TW_HC8_SYMS=sy(f('ahc4')))
 run(TW/'build_gate.py',f('amarkers'),f('agate'),'--engine','none','--bjr',G,log='arm_gate')
 # The Gate art is EVO's standalone panel. Chain it onto the eight-slot
 # pad handlers, and connect only the existing own8 engine. Never patch
 # the three-key state machine. GZ is outside ARM's selector (y >= 232).
 translate(TW/'build_gate.py',TW/'arm_button.py',[
 ("assert not (BUTTON and BJR),","assert BUTTON and BJR and ENGINE=='none',"),
 ("opt('--mk2') and ENGINE == 'stock'","opt('--mk2') and ENGINE == 'none'"),
 ("TOUCH_PREV == bm.TOUCH_FN and UI_PREV == bm.REFRESH_FN","TOUCH_PREV == 0x091ca160 and UI_PREV == 0x091ca928")])
 run(TW/'arm_button.py',f('amarkers'),f('button'),'--engine','none','--bjr',G,'--stock',S,'--mk2',K)
def diff(a,b):
 assert len(a)==len(b) and len(a)%4==0
 return [int(i)*4+B for i in np.flatnonzero(np.frombuffer(a,'<u4')!=np.frombuffer(b,'<u4'))]
def check():
 q=f('gate').read_bytes()
 d=f('agate').read_bytes()
 z=f('button').read_bytes()
 assert len(q)==len(d) and B+len(z)<LIMIT
 old=bytearray(q)
 assert all(u==255 for u in S.read_bytes()[OLD-B:STOP-B])
 old[NEW-B:NEW-B+STOP-OLD]=old[OLD-B:STOP-B]
 old[OLD-B:STOP-B]=b'\xff'*(STOP-OLD)
 end=B+len(S.read_bytes())
 old[end-B:NEW-B]=b'\xff'*(NEW-end)
 changes=diff(old,d)
 for loc in changes:assert U(d,loc)==mapped(U(old,loc)),(hex(loc),hex(U(old,loc)),hex(U(d,loc)))
 assert len(changes)>130
 bz=js(sy(f('button')))
 assert bz['BUTTON']==1 and bz['ENGINE']=='none' and bz['RECT'][1]+bz['RECT'][3]<=232
 assert bz['ACC_PREV']==U(d,0x8b29710) and bz['TOUCH_PREV']==U(d,0x8d5278c) and bz['UI_PREV']==U(d,0x8e63804)
 for a in ('VAR_GATE','GATE_ENG','G_SLOT','G_STATE'):assert bz[a]==js(G)[a]
 # GATE UI must add only three chain heads and the new art/code in
 # padding beyond the prior end. No changed instructions in GATE methods.
 oldend=js(sy(f('agate')))['AREA_USED']
 assert oldend%4==0
 assert set(diff(d[:oldend-B],z[:oldend-B]))=={0x8b29710,0x8d5278c,0x8e63804}
 return changes
def move():
 changes=check()
 old=f('gate').read_bytes();new=f('button').read_bytes()
 q=bytearray(f('safe').read_bytes());meta=js(sy(f('safe')))
 assert meta['own8']['gate']=={k:v for k,v in js(G).items() if k!='GATE'}
 assert meta['failsafe_test']==0 and U(q,js(G)['GATE_ENG'])==1
 assert q[0x1300000:]==f('p8').read_bytes()[0x1000:0x6dc30]
 assert not any(q[len(old):len(new)])
 q[len(old):len(new)]=new[len(old):]
 q[NEW-B:NEW-B+STOP-OLD]=q[OLD-B:STOP-B]
 q[OLD-B:STOP-B]=b'\xff'*(STOP-OLD)
 # Changes in the GUI match the paired assembly above. Only owned, retired
 # instructions may have stopped referring to their data in route B.
 retired=meta['retired']['hc4']
 zero=[]
 for loc in changes:
  if loc in (0x8d2eac0,0x8d302c4,0x8d307f0,0x8d309c8,0x8d817e8,0x8d81adc):
   # The nine-slot engine deliberately restores the previous three-slot LRU hooks.
   assert U(q,loc)==U(S.read_bytes(),loc)
   continue
  if U(q,loc)==0:
   assert any(lo<=loc-DELTA<=hi-4 for lo,hi in retired),hex(loc)
   zero.append(loc)
  else:
   v=U(old,loc-DELTA if NEW<=loc<NEW+STOP-OLD else loc)
   W(q,loc,mapped(v),v)
 # Rebind the 29 branch-independent literal loads in the own8 shims.
 points={}
 for i in range(meta['shim_base']-B,meta['code_used']-B,4):
  v=U(q,B+i)
  if mapped(v)==v:continue
  users=[pc+B for pc in range(i-1026,i,2) if q[pc+1]>>4==13 and ((pc+4)&~3)+4*q[pc]==i]
  assert users,(hex(B+i),hex(v))
  W(q,B+i,mapped(v),v)
  points[hex(B+i)]=[hex(v),hex(mapped(v)),list(map(hex,users))]
 assert len(points)==29
 info=js(sy(f('button')))
 for n in ('ACC_LIT','TOUCH_LIT','UI_SLOT'):
  loc=info[n];W(q,loc,U(new,loc),U(f('agate').read_bytes(),loc))
 last=js(sy(f('agate')))['AREA_USED']-B
 assert not any(x!=255 for x in q[last:len(old)])
 q[last:len(new)]=new[last:]
 assert q[0x1300000:]==f('safe').read_bytes()[0x1300000:]
 (out/'map.json').write_text(json.dumps(dict(gui=list(map(hex,changes)),retired=list(map(hex,zero)),shims=points,sha256=H(q)),indent=2))
 return q
if __name__=='__main__':
 if 'build' in sys.argv:assemble()
 r=move()
 f('moved').write_bytes(r)
 print('relocated',H(r))
