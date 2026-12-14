"""Independent allowed-byte audit and SH4 trace comparison, pre/post 3.05."""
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
 prev=P.parent/'phase305'
 prior=(P/'safe/candidate_application.bin').read_bytes()
 assert H(prior)=='1c4da256bc2971d694e2c205dae09240b2bad39e476f432c46b02ae6a8246ebc'
 assert prior==(prev/'qa/arma/candidate_application.bin').read_bytes()==(prev/'qa/armb/candidate_application.bin').read_bytes()
 delivery=js(prev/'qa/DELIVERY.json')
 archive=P.parents[1]/'outputs'/delivery['zip']
 assert H(archive.read_bytes())==delivery['sha256']=='8b2ea761d08c838d95ec93fc16d68c3889c83bf92e336af0c99ad93a1563745b'
 assert (P/'safe/XDJ700M.UPD').read_bytes()==(archive.with_suffix('')/'XDJ700M.UPD').read_bytes()
 assert H((P/'safe/XDJ700M.UPD').read_bytes())==delivery['upd']=='59dbb1b35a0a02a06defc374cb8cce4fef7b234df670ffc92d4cfc8ff8135edb'
 assert raw==(P/'qa/armb/candidate_application.bin').read_bytes() and len(raw)==len(prior)
 assert (app.parent/'measure.lzss').read_bytes()==(P/'qa/armb/measure.lzss').read_bytes()
 diff=np.flatnonzero(np.frombuffer(raw,'u1')!=np.frombuffer(prior,'u1'))
 assert H(raw)=='ab4a4dc86b8116c0d9369e5f7de68955decf90a594acb90f9548e214ff5725d5'
 assert H((app.parent/'measure.lzss').read_bytes())=='57b0374a97950bccd31902c092c7301dc24ac8e5606fd143d3275399d3c8f357'
 areas={0x8dbdd04:4,0x8dbdfbc:4,0x92a21cc:4,0x9286a00:148,0x8dbec84:4,0x8dbe9e2:4,0x91c472c:2}
 allowed={a+i for a,n in areas.items() for i in range(n)}
 assert len(diff)==157 and not set(B+diff)-allowed
 for p in (0x8dbdd04,0x8dbdfbc):
  assert U(prior,p)==0x8db7b58 and U(raw,p)==0x92a1e8a
 assert U(raw,0x92a21cc)==0xe7369ec and U(raw,0x8dbec84)==0x9286a00
 assert U(raw,0x8dbe9e2)==0x0009410b
 assert not any(prior[0x1286a00:0x1289000]) and raw[0x1286a00:0x1286a94]==(app.parent/'page.code').read_bytes()
 assert not any(i.encode('utf-16le') in raw for i in ('TYPE 3','STACKED','BROWSER PREVIEW','60 FPS'))
 for d,x,s in [(prior,16,'3.05'),(raw,16,'3.06')]:
  assert d[0x11c471c:0x11c4738].decode('utf-16le')=='MAIN '+s+' TEST'
  assert [h(d,n) for n in (0x91be886,0x91be888,0x91be88a,0x91be890,0x91bf368,0x91bf36e,0x91bf370)]==[0xe100|x,0x8900,0xe174,0x1f17,0xe047,0x7800|(-x&255),0x3806]
  assert h(d,0x91be90e)==232 and U(d,0x91be920)==0x400048
  assert U(d,0x91be928)==0x8c2d510 and h(d,0x91bf42a)==263 and h(d,0x91bf42c)==503
  assert U(d,js(prev/'qa/arma/gate_final.json')['GATE_ENG'])==1
 left=trace(prior);right=trace(raw)
 assert len(left)==576 and left==right
 report=dict(raw=H(raw),base=H(prior),changed_bytes=len(diff),areas={hex(k):v for k,v in areas.items()},app_size_delta=0,compressed_delta=(app.parent/'measure.lzss').stat().st_size-(prev/'qa/arma/measure.lzss').stat().st_size,scope='secondary playlist callers, selected text and artist scroll, version',unapproved_changes=0,branch_pairs=len(left),all_registers_equal=True,hardware=False)
 (P/'qa/audit306.json').write_text(json.dumps(report,indent=2))
 print(report)
if __name__=='__main__':independent()
