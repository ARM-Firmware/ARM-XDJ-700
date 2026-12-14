"""Independent allowed-byte audit and SH4 trace comparison, pre/post 3.07."""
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
 prev=P.parent/'phase307c'
 prior=(P/'safe/candidate_application.bin').read_bytes()
 assert H(prior)=='0c9cbee6877bdde114995b4c87c7bebcd9602a80a6b65303dff7152e0cb5d9e2'
 assert prior==(prev/'qa/arma/candidate_application.bin').read_bytes()==(prev/'qa/armb/candidate_application.bin').read_bytes()
 delivery=js(prev/'qa/DELIVERY.json')
 archive=P.parents[1]/'outputs'/delivery['zip']
 assert H(archive.read_bytes())==delivery['sha256']=='4eaf941a42d70265d91356c75a6fd26b9f3dffbe08c7cd5b4c3b63a9fff5ca3c'
 assert (P/'safe/XDJ700M.UPD').read_bytes()==(archive.with_suffix('')/'XDJ700M.UPD').read_bytes()
 assert H((P/'safe/XDJ700M.UPD').read_bytes())==delivery['upd']=='0efb278a8c8c9ce778e9ddef08e834d101911e663dea724e825e2d54e1577591'
 assert raw==(P/'qa/armb/candidate_application.bin').read_bytes() and len(raw)==len(prior)
 assert (app.parent/'measure.lzss').read_bytes()==(P/'qa/armb/measure.lzss').read_bytes()
 diff=np.flatnonzero(np.frombuffer(raw,'u1')!=np.frombuffer(prior,'u1'))
 assert H(raw)=='136f8a10d9e83295a6f013a840718abfd145b4a3bb8e57566daeabfb7c9c5f9a'
 assert H((app.parent/'measure.lzss').read_bytes())=='f1dafc4acafbc062f928acb2fe83685e3ad322b167725b361d81b73c472b387b'
 areas={0x92a1c3e:32,0x91c472c:2}
 allowed={a+i for a,n in areas.items() for i in range(n)}
 assert len(diff)==22 and not set(B+diff)-allowed
 assert raw[0x12a1c3e:0x12a1c5e]==bytes.fromhex('1060048807892f8805895a8803895b8801896088588b158501e20d6126315389')
 probes=0
 for data,types in [(prior,{4,47,90}),(raw,{4,47,90,91,96})]:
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
 for d,x,s in [(prior,16,'3.07'),(raw,16,'3.08')]:
  assert d[0x11c471c:0x11c4738].decode('utf-16le')=='MAIN '+s+' TEST'
  assert [h(d,n) for n in (0x91be886,0x91be888,0x91be88a,0x91be890,0x91bf368,0x91bf36e,0x91bf370)]==[0xe100|x,0x8900,0xe174,0x1f17,0xe047,0x7800|(-x&255),0x3806]
  assert h(d,0x91be90e)==232 and U(d,0x91be920)==0x400048
  assert U(d,0x91be928)==0x8c2d510 and h(d,0x91bf42a)==263 and h(d,0x91bf42c)==503
  assert U(d,js(prev/'qa/arma/gate_final.json')['GATE_ENG'])==1
 left=trace(prior);right=trace(raw)
 assert len(left)==576 and left==right
 report=dict(raw=H(raw),base=H(prior),changed_bytes=len(diff),areas={hex(k):v for k,v in areas.items()},app_size_delta=0,compressed_delta=(app.parent/'measure.lzss').stat().st_size-(prev/'qa/arma/measure.lzss').stat().st_size,filter_probes=probes,scope='playlist row type guard and version',unapproved_changes=0,branch_pairs=len(left),all_registers_equal=True,hardware=False)
 (P/'qa/audit308.json').write_text(json.dumps(report,indent=2))
 print(report)
if __name__=='__main__':independent()

