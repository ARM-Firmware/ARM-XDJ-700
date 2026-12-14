"""Incremental correction to MAIN 3.06 TEST. Only the playlist UI is changed."""
from pathlib import Path
import struct,json,subprocess,sys,hashlib,os
P=Path(__file__).resolve().parent
BASE=0x8000000
def H(b):return hashlib.sha256(b).hexdigest()
def build(source,out):
 raw=source.read_bytes()
 if not __debug__ or H(raw)!='ab4a4dc86b8116c0d9369e5f7de68955decf90a594acb90f9548e214ff5725d5':raise ValueError('ARM 3.06 required')
 if out.resolve()==source.parent.resolve():raise ValueError('Use separate folders')
 if os.environ.get('SH_ELF_BIN'):tc=Path(os.environ['SH_ELF_BIN'])
 else:
  sys.path.insert(0,str(P.parent/'phase252/tools'))
  from toolchain import resolve_toolchain
  tc=resolve_toolchain()
 out.mkdir(parents=True,exist_ok=True)
 obj=out/'wheel.o'
 subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-c',P/'wheel.S','-o',obj],check=True)
 lst=subprocess.check_output([tc/'sh-elf-objdump.exe','-dr',obj])
 assert b'R_SH_' not in lst and b'00000000 <wheel>' in lst
 (out/'wheel.lst').write_bytes(lst)
 subprocess.run([tc/'sh-elf-objcopy.exe','-O','binary','-j','.text',obj,out/'wheel.code'],check=True)
 code=(out/'wheel.code').read_bytes()
 d=bytearray(raw)
 changes=[]
 def put(a,b,c,role):
  i=a-BASE
  assert b==d[i:i+len(b)]==raw[i:i+len(b)] and len(b)==len(c)>0
  d[i:i+len(c)]=c
  changes.append(dict(address=hex(a),size=len(c),name=role,changed=sum(x!=y for x,y in zip(b,c))))
 def ptr(a,b,c,n):put(a,struct.pack('<I',b),struct.pack('<I',c),n)
 assert len(code)<=320 and not any(raw[0x1286b00:0x1286c40])
 assert b'000000a0 <wheel_event>' in lst
 put(0x9286b00,bytes(len(code)),code,'retire prior artist and check queued events')
 ptr(0x8dc0c70,0x8dbdb30,0x9286b00,'secondary page')
 ptr(0x8dc1210,0x8dbfd24,0x9286ba0,'start and guarded artist tick')
 put(0x8dc0d1e,bytes.fromhex('55a1'),bytes.fromhex('4ca1'),'route event 5 with 4')
 put(0x91c472c,b'6\0',b'7\0','MAIN 3.07 TEST')
 assert len(d)==len(raw)
 meta=dict(app=H(d),base=H(raw),edits=changes,bytes=len(d),hardware=False)
 for k,v in [('candidate_application.bin',d),('LAB.json',json.dumps(meta,indent=2).encode())]:
  f=out/k
  if f.exists() and f.read_bytes()!=v:raise ValueError(str(f))
  f.write_bytes(v)
 print(H(d),len(code),sum(c['changed'] for c in changes))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
