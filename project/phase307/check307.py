"""Independent allowed-byte audit and SH4 trace comparison, pre/post 3.06."""
from regress import *
import struct,itertools
sys.path.insert(0,str(X/'lib'))
from xdjtools.sh4emu import CPU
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
def independent():
 protect()
 prev=P.parent/'phase306'
 prior=(P/'safe/candidate_application.bin').read_bytes()
 assert H(prior)=='ab4a4dc86b8116c0d9369e5f7de68955decf90a594acb90f9548e214ff5725d5'
 assert prior==(prev/'qa/arma/candidate_application.bin').read_bytes()==(prev/'qa/armb/candidate_application.bin').read_bytes()
 delivery=js(prev/'qa/DELIVERY.json')
 archive=P.parents[1]/'outputs'/delivery['zip']
 assert H(archive.read_bytes())==delivery['sha256']=='a0842b2383837d8a920107d0ef44ffec2f375cd88ad71d96918bdd181e129162'
 assert (P/'safe/XDJ700M.UPD').read_bytes()==(archive.with_suffix('')/'XDJ700M.UPD').read_bytes()
 assert H((P/'safe/XDJ700M.UPD').read_bytes())==delivery['upd']=='ab458431c86b0cd901bdcc4c1ff38f2990bf10d1f342614c444818a468eee87e'
 assert raw==(P/'qa/armb/candidate_application.bin').read_bytes() and len(raw)==len(prior)
 assert (app.parent/'measure.lzss').read_bytes()==(P/'qa/armb/measure.lzss').read_bytes()
 diff=np.flatnonzero(np.frombuffer(raw,'u1')!=np.frombuffer(prior,'u1'))
 assert H(raw)=='0c9cbee6877bdde114995b4c87c7bebcd9602a80a6b65303dff7152e0cb5d9e2'
 assert H((app.parent/'measure.lzss').read_bytes())=='45a63c7634e9ee164f8d78bcebca3e575aa0bf8c94a20e47d44a14b234c3ed98'
 areas={0x8dc0c70:4,0x8dc1210:4,0x8dc0d1e:2,0x9286b00:240,0x91c472c:2}
 allowed={a+i for a,n in areas.items() for i in range(n)}
 assert len(diff)==223 and not set(B+diff)-allowed
 assert U(prior,0x8dc0c70)==0x8dbdb30 and U(raw,0x8dc0c70)==0x9286b00
 assert U(prior,0x8dc1210)==0x8dbfd24 and U(raw,0x8dc1210)==0x9286ba0
 assert h(prior,0x8dc0d1e)==0xa155 and h(raw,0x8dc0d1e)==0xa14c
 assert (h(raw,0x8dc0d1e)&4095)*2+0x8dc0d22==0x8dc0fba
 assert not any(prior[0x1286b00:0x1286bf0]) and raw[0x1286b00:0x1286bf0]==(app.parent/'wheel.code').read_bytes()
 assert not any(i.encode('utf-16le') in raw for i in ('TYPE 3','STACKED','BROWSER PREVIEW','60 FPS'))
 for d,x,s in [(prior,16,'3.06'),(raw,16,'3.07')]:
  assert d[0x11c471c:0x11c4738].decode('utf-16le')=='MAIN '+s+' TEST'
  assert [h(d,n) for n in (0x91be886,0x91be888,0x91be88a,0x91be890,0x91bf368,0x91bf36e,0x91bf370)]==[0xe100|x,0x8900,0xe174,0x1f17,0xe047,0x7800|(-x&255),0x3806]
  assert h(d,0x91be90e)==232 and U(d,0x91be920)==0x400048
  assert U(d,0x91be928)==0x8c2d510 and h(d,0x91bf42a)==263 and h(d,0x91bf42c)==503
  assert U(d,js(prev/'qa/arma/gate_final.json')['GATE_ENG'])==1
 left=trace(prior);right=trace(raw)
 assert len(left)==576 and left==right
 report=dict(raw=H(raw),base=H(prior),changed_bytes=len(diff),areas={hex(k):v for k,v in areas.items()},app_size_delta=0,compressed_delta=(app.parent/'measure.lzss').stat().st_size-(prev/'qa/arma/measure.lzss').stat().st_size,scope='artist scroll lifetime and timer dispatch, version',unapproved_changes=0,branch_pairs=len(left),all_registers_equal=True,hardware=False)
 (P/'qa/audit307.json').write_text(json.dumps(report,indent=2))
 print(report)
if __name__=='__main__':independent()
