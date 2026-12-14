"""Independent bounds on changes in the integrated RAW relative to ARM and EVO layers."""
from regress import *
def verify():
 protect()
 original=N.read_bytes()
 clean_arm=(P/'base/builda/no_stack.bin').read_bytes()
 assert H(clean_arm)=='debb66fe24a2c0113e601db71965e1212646727c4de162e5e20b0e4e5c3530ce'
 assert clean_arm==(P/'base/buildb/no_stack.bin').read_bytes()
 portable=f('moved').read_bytes()
 stock=S.read_bytes()
 legacy=js(orig/'MANIFEST.json')['type3_hooks']
 assert len(legacy)==30 and U(raw,0x8dfc28c)==U(stock,0x8dfc28c)
 retained={}
 for h in legacy:
  address=int(h['address'],16); expected=bytes.fromhex(h['before']);p=address-B
  if address in (0x8d4a1b0,0x8d4a6dc):
   assert U(original,address)==U(raw,address)==0x91d02e0 and int.from_bytes(bytes.fromhex(h['after']),'little')==0x91ca914
  elif address==0x91c471c:
   assert original[p:p+len(expected)]=='MAIN 2.52 TEST'.encode('utf-16le') and bytes.fromhex(h['after'])=='MAIN 2.44 TEST'.encode('utf-16le')
  else:assert original[p:p+len(expected)]==bytes.fromhex(h['after'])
  if raw[p:p+len(expected)]==expected:kind='restored'
  elif address==0x8061764:
   assert not any(raw[p:p+len(expected)])
   kind='unused DSP space'
  elif address in (0x8d4c18c,0x8d4a1b0,0x8d4a6dc,0x91bd928,0x91be0c8,0x91c471c):
   assert raw[p:p+len(expected)]==clean_arm[p:p+len(expected)]
   kind='pitch or settings migration or version'
  else:raise AssertionError(h)
  retained[hex(address)]=kind
 # Every byte in the original executable must derive from either of the
 # two verified layers, except the literal connecting Gate to the touch path.
 n=len(stock)
 views=[np.frombuffer(data,'u1',n) for data in (raw,clean_arm,portable,stock)]
 f0,arm,evo,base=views
 bad=(f0!=arm)&(f0!=evo)
 allowed=[0x80614d0,*BASE_LIT]
 for site in allowed:bad[site-B:site-B+4]=False
 assert not bad.any(),[hex(B+int(i)) for i in np.flatnonzero(bad)[:12]]
 assert all(U(raw,l)==TABLE for l in BASE_LIT) and U(raw,0x80614d0)==0x929fe70
 # ARM's existing insertions in unused 700 DSP program space survive.
 assert U(clean_arm,0x80614d0)==0x8dd0128 and U(raw,0x91ca3d4)==0x8dd0128
 for lo,hi in ((0x611e8,0x614d0),(0x614d4,0x61764),(0x69214,0x6bb5c)):
  assert raw[lo:hi]==clean_arm[lo:hi] and not any(portable[lo:hi])
 assert raw[PADS-B:]==portable[PADS-B:] and raw[0x1300000:]==f('p8').read_bytes()[0x1000:0x6dc30]
 assert not any(raw[len(clean_arm):PADS-B])
 assert raw[0x11d0280:0x11d0280+(orig/'fine.bin').stat().st_size]==clean_arm[0x11d0280:0x11d0280+(orig/'fine.bin').stat().st_size]
 assert raw[TABLE-B:TABLE-B+22*52]==clean_arm[PRIOR-B:PRIOR-B+22*52]
 assert U(raw,0x91c4718)==24 and U(raw,TABLE+8)==2
 assert H((app.parent/'input.bin').read_bytes())==H(arm_inputs(portable))
 assert not any(t in raw for t in (b'TYPE 3','TYPE 3'.encode('utf-16le')))
 # No additional ARM SH4 mov.l reads of a stale stock three-key array.
 sys.path.insert(0,str(M))
 import own8
 v=np.frombuffer(raw,'<u4')&0x1fffffff
 for lo,sz,name,_ in own8.RANGES:
  for i0 in np.flatnonzero((v>=lo)&(v<lo+sz)):
   i=4*int(i0)
   if (0xbe8d6c<=i<0xc2125c) or 0x1000<=i<0x611e8 or i>=0x1300000:continue
   users=[hex(B+j) for j in range(max(0,i-1024),i,2) if raw[j+1]>>4==13 and ((j+4)&~3)+4*raw[j]==i]
   assert not users,(hex(B+i),name,users)
 rpt=dict(passed=True,raw=H(raw),base=H(original),raw_bytes=len(raw),main_end=hex(B+len(raw)),arm_no_stack=H(clean_arm),removals=retained,rows=24,phase=2,added_rows=[22,23],hook=hex(U(raw,0x80614d0)),legacy_slot_loads=0,native_window_changed_bytes=int((f0!=arm).sum()),stock_bytes=len(stock),raw_vs_252_equal_prefix_bytes=int((np.frombuffer(raw,'u1',len(original))==np.frombuffer(original,'u1')).sum()),previous_size=len(original),hardware=False)
 (P/'qa/SCOPE.json').write_text(json.dumps(rpt,indent=2))
 print(rpt['raw'],rpt['native_window_changed_bytes'])
if __name__=='__main__':verify()
