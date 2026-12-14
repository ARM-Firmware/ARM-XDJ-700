"""Merge pinned ARM panels and the dual-bank EVO transport into a lab RAW only."""
from relocate import *
TABLE=0x091c5400
PRIOR=0x091c4804
LOOKUP=0x8b29710
TOUCH=0x08d5278c
REFRESH=0x08e63804
BASE_LIT=(0x8dd23f4,0x8dd272c,0x8dd2a58,0x8dd2aec)
CNT_LIT=(0x8dd23f0,0x8dd2758,0x8dd2a54,0x8dd2ae8)
def arm_inputs(q):
 a=clean()
 before=S.read_bytes()
 frozen=bytes(a)
 assert len(a)==0x11cc000 and not any(q[0x611e8:0x61764]) and not any(q[0x69214:0x6bb5c])
 meta=js(sy(f('safe')))
 assert meta['failsafe_end']<=0x80611e8 and meta['code_used']<meta['failsafe']
 # Before EVO these ARM sections used gaps in the 700 DSP image. After
 # transport replacement they lie *past* the new code and outside the
 # uploaded DSP, which is now at 0x09300000 and must match port8 exactly.
 mask=np.frombuffer(q,'u1',len(before))!=np.frombuffer(before,'u1')
 skip=[(0x80611e8,0x8061764),(0x8069214,0x806bb5c)]+[(k,k+4) for k in (*BASE_LIT,*CNT_LIT,TOUCH)]
 for lo,hi in skip:mask[lo-B:hi-B]=False
 collision=np.flatnonzero(mask & (np.frombuffer(a,'u1',len(before))!=np.frombuffer(before,'u1')))
 assert not len(collision),[hex(B+i) for i in collision[:12]]
 np.frombuffer(a,'u1',len(before))[mask]=np.frombuffer(q,'u1',len(before))[mask]
 assert a[0x1000:0x611e8]==q[0x1000:0x611e8] and a[0x6bb5c:0x6dc30]==q[0x6bb5c:0x6dc30]
 assert a[NEW-B:NEW-B+STOP-OLD]==b'\xff'*(STOP-OLD)
 a[NEW-B:NEW-B+STOP-OLD]=q[NEW-B:NEW-B+STOP-OLD]
 assert U(a,TOUCH)==0x08061330
 W(a,0x080614d0,U(q,TOUCH),0x08dd0128)
 # Byte 7 belongs to ARM. Keep EVO's byte 6 high bit and Gate in byte 5,
 # but defer autoload to each rekordbox track. No 2nd writer of ARM's byte.
 code=bytes.fromhex('2784fcc906d112611b202780')
 assert a[0x11c8f40:0x11c8f4c]==code and a[0x11c8f7a:0x11c8f7e]==bytes.fromhex('478403c9')
 a[0x11c8f40:0x11c8f4c]=bytes.fromhex('0900')*6
 a[0x11c8f7a:0x11c8f7e]=bytes.fromhex('00e00900')
 # Keep all 22 existing indices including pitch/BPM and move the callable
 # sentinel to the new end. No record aliasing with the fine-pitch state.
 table=U(q,BASE_LIT[0])
 assert U(q,U(q,CNT_LIT[0]))==19 and U(a,0x91c4718)==22
 old=frozen[PRIOR-B:PRIOR-B+23*52]
 assert U(q,table+3*52)==0xa91c8ae0 and U(q,table+4*52)==0xa929a500
 rows=old[:22*52]+q[table-B+3*52:table-B+5*52]+old[22*52:]
 assert len(rows)==25*52 and a[TABLE-B:TABLE-B+len(rows)]==b'\xff'*len(rows)
 a[TABLE-B:TABLE-B+len(rows)]=rows
 for p in (*BASE_LIT,0x91c3578,0x91c3640):W(a,p,TABLE,PRIOR)
 for p in (0x91c366c,0x91c3704,0x91c373c,0x91c3794):W(a,p,TABLE+20*52,PRIOR+20*52)
 W(a,0x91c4718,24,22)
 assert all(U(a,p)==0x91c4718 for p in CNT_LIT)
 return a
def make(folder):
 q=move()
 ip=arm_inputs(q)
 result=fine(panels(ip,folder,TABLE,True),folder)
 assert len(result)<=PADS-B
 result+=b'\0'*(PADS-B-len(result))+q[PADS-B:]
 for k,v in js(G).items():
  if k=='GATE':continue
  W(result,v,U(q,v),0xffffffff)
 assert result[0x1300000:]==q[0x1300000:]
 assert U(result,0x8dfc28c)==0x08b3f472 and U(result,TABLE+8)==2
 for site in [0x08d4c18c,0x08d4a1b0,0x08d4a6dc,0x08d364d0,0x091c3be4,0x091bd928,0x091be0c8]:
  assert U(result,site)==U((P/'base/builda/no_stack.bin').read_bytes(),site)
 assert result[0x91c4804-B:0x91c4804-B+22*52]==result[TABLE-B:TABLE-B+22*52]
 anchors=js(sy(f('button')))
 assert U(result,U(result,0x8dd2dc0)+8)==anchors['labels']['gz_ui']
 assert U(result,0x80614d0)==anchors['labels']['gz_touch']
 for key in ('gz_acc','gz_ui','gz_touch'):
  pos=struct.pack('<I',anchors['labels'][key])
  assert pos in result,key
 print(H(result),hex(B+len(result)))
 (folder/'candidate_application.bin').write_bytes(result)
 (folder/'LAB.json').write_text(json.dumps(dict(version='ARM 3.00 LAB',protected=SHA,app=H(result),package=False,hardware=False,menu_rows=24,phase_choices=2,gate=js(G)),indent=2))
 protect()
 return result
if __name__=='__main__':make(P/'qa'/('arm'+sys.argv[1]))
