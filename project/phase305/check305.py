"""Independent allowed-byte audit and SH4 trace comparison, pre/post 3.04."""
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
 prev=P.parent/'phase304'
 prior=(P/'safe/candidate_application.bin').read_bytes()
 assert H(prior)=='60ace9f93bff9a394f13d5023839566bbc3f11ba313055480b647fe36a4e14c9'
 assert prior==(prev/'qa/arma/candidate_application.bin').read_bytes()==(prev/'qa/armb/candidate_application.bin').read_bytes()
 delivery=js(prev/'qa/DELIVERY.json')
 archive=P.parents[1]/'outputs'/delivery['zip']
 assert H(archive.read_bytes())==delivery['sha256']=='b5785a06022bb9ccbf48446aef779500e6b1a62b64a1c115b9a49fecb1725507'
 assert (P/'safe/XDJ700M.UPD').read_bytes()==(archive.with_suffix('')/'XDJ700M.UPD').read_bytes()
 assert H((P/'safe/XDJ700M.UPD').read_bytes())==delivery['upd']=='79c359ec99d61beb126838f95c8f78078584ef5eeb3634c7ec82e4e4dbe69a76'
 assert raw==(P/'qa/armb/candidate_application.bin').read_bytes() and len(raw)==len(prior)
 assert (app.parent/'measure.lzss').read_bytes()==(P/'qa/armb/measure.lzss').read_bytes()
 diff=np.flatnonzero(np.frombuffer(raw,'u1')!=np.frombuffer(prior,'u1'))
 assert H(raw)=='1c4da256bc2971d694e2c205dae09240b2bad39e476f432c46b02ae6a8246ebc'
 assert H((app.parent/'measure.lzss').read_bytes())=='22aba45afe6b5829f0981a6c27b80805a6ff4f592961a201b3236c9f34622e16'
 areas={k:4 for k in (0x8bbe45c,0x8c256c8,0x8ce2d00,0x8ce2e50,0x8ce3a70,0x8b8f3a4,0x8b8f554,0x8b99b40,0x8b8e354,0x8b8eedc,0x8b96270,0x8b9652c,0x8bbe44c,0x8dbe58c,0x9232230,0x8dbec98)}
 for a in areas:assert 0x92a1000<=U(raw,a)<0x92a1000+5332
 areas.update({0x8dbead4:2,0x8db7d06:10,0x91c472c:2,0x9286a00:3164,0x92a1000:5332})
 allowed=set()
 for a,n in areas.items():allowed.update(range(a,a+n))
 assert not set(B+diff)-allowed and len(diff)==8249
 assert not any(raw[0x1286a00:0x1289000]) and not any(prior[0x12a1000:0x12e0000])
 assert h(raw,0x91c472c)==53 and h(raw,0x8dbead4)==0x4d0b and U(raw,0x8db7d0c)==js(app.parent/'playlist.json')['artist_label']
 assert js(app.parent/'playlist.json')['state_end']<=0x92e0000
 assert not any(i.encode('utf-16le') in raw for i in ('TYPE 3','STACKED','BROWSER PREVIEW','60 FPS'))
 for d,x,s in [(prior,16,'3.04'),(raw,16,'3.05')]:
  assert d[0x11c471c:0x11c4738].decode('utf-16le')=='MAIN '+s+' TEST'
  assert [h(d,n) for n in (0x91be886,0x91be888,0x91be88a,0x91be890,0x91bf368,0x91bf36e,0x91bf370)]==[0xe100|x,0x8900,0xe174,0x1f17,0xe047,0x7800|(-x&255),0x3806]
  assert h(d,0x91be90e)==232 and U(d,0x91be920)==0x400048
  assert U(d,0x91be928)==0x8c2d510 and h(d,0x91bf42a)==263 and h(d,0x91bf42c)==503
  assert U(d,js(app.parent/'gate_final.json')['GATE_ENG'])==1
 left=trace(prior);right=trace(raw)
 assert len(left)==576 and left==right
 report=dict(raw=H(raw),base=H(prior),changed_bytes=len(diff),areas={hex(k):v for k,v in areas.items()},app_size_delta=0,compressed_delta=(app.parent/'measure.lzss').stat().st_size-(prev/'qa/arma/measure.lzss').stat().st_size,scope='artist marquee and coloured key, USB and LINK, version',unapproved_changes=0,branch_pairs=len(left),all_registers_equal=True,hardware=False)
 (P/'qa/audit305.json').write_text(json.dumps(report,indent=2))
 print(report)
if __name__=='__main__':independent()
