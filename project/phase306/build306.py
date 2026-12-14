"""Incremental correction to MAIN 3.05 TEST. Only the playlist UI is changed."""
from pathlib import Path
import struct,json,subprocess,sys,hashlib,os
P=Path(__file__).resolve().parent
BASE=0x8000000
def H(b):return hashlib.sha256(b).hexdigest()
def build(source,out):
 raw=source.read_bytes()
 if not __debug__ or H(raw)!='1c4da256bc2971d694e2c205dae09240b2bad39e476f432c46b02ae6a8246ebc':raise ValueError('ARM 3.05 required')
 if out.resolve()==source.parent.resolve():raise ValueError('Use separate folders')
 if os.environ.get('SH_ELF_BIN'):tc=Path(os.environ['SH_ELF_BIN'])
 else:
  sys.path.insert(0,str(P.parent/'phase252/tools'))
  from toolchain import resolve_toolchain
  tc=resolve_toolchain()
 out.mkdir(parents=True,exist_ok=True)
 obj=out/'page.o'
 subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-c',P/'page.S','-o',obj],check=True)
 lst=subprocess.check_output([tc/'sh-elf-objdump.exe','-dr',obj])
 assert b'R_SH_' not in lst and b'00000000 <page_flags>' in lst
 (out/'page.lst').write_bytes(lst)
 subprocess.run([tc/'sh-elf-objcopy.exe','-O','binary','-j','.text',obj,out/'page.code'],check=True)
 code=(out/'page.code').read_bytes()
 d=bytearray(raw)
 changes=[]
 def put(a,b,c,role):
  i=a-BASE
  assert b==d[i:i+len(b)]==raw[i:i+len(b)] and len(b)==len(c)>0
  d[i:i+len(c)]=c
  changes.append(dict(address=hex(a),size=len(c),name=role,changed=sum(x!=y for x,y in zip(b,c))))
 def ptr(a,b,c,n):put(a,struct.pack('<I',b),struct.pack('<I',c),n)
 # Both inlined secondary loops keep row in r11 and use r14 for other work.
 # They are column 1 by construction. Skip only the generic column check.
 assert raw[0x12a1e84:0x12a1e92]==bytes.fromhex('e3600188148b1cd001500488108b')
 ptr(0x8dbdd04,0x8db7b58,0x92a1e8a,'rows 1-6')
 ptr(0x8dbdfbc,0x8db7b58,0x92a1e8a,'row 7')
 ptr(0x92a21cc,0xe7369f4,0xe7369ec,'match selection used by the native artist text')
 assert len(code)<=256 and not any(raw[0x1286a00:0x1289000])
 put(0x9286a00,bytes(len(code)),code,'measured artist request')
 ptr(0x8dbec84,0xba39ab4,0x9286a00,'playlist scroll dispatcher')
 put(0x8dbe9e2,bytes.fromhex('1c355c00'),bytes.fromhex('0b410900'),'load effective flags')
 put(0x91c472c,b'5\0',b'6\0','MAIN 3.06 TEST')
 assert len(d)==len(raw)
 meta=dict(app=H(d),base=H(raw),edits=changes,bytes=len(d),hardware=False)
 for k,v in [('candidate_application.bin',d),('LAB.json',json.dumps(meta,indent=2).encode())]:
  f=out/k
  if f.exists() and f.read_bytes()!=v:raise ValueError(str(f))
  f.write_bytes(v)
 print(H(d),len(code),sum(c['changed'] for c in changes))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
