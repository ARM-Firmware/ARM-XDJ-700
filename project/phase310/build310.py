"""Incremental ARM 3.10 TEST build from the exact 3.09 application. GPL-3.0."""
from pathlib import Path
import hashlib,sys,os,json,subprocess,struct
P=Path(__file__).resolve().parent
BASE='8435757536110bf90f16e0d4ce1643e45adfb21f0e90d4ecd86cffde7cd5cdb9'
B=0x8000000
def H(data):return hashlib.sha256(data).hexdigest()
def build(source,out):
 raw=source.read_bytes()
 if not __debug__ or H(raw)!=BASE:raise ValueError('ARM 3.09 TEST required')
 assert out.resolve()!=source.parent.resolve()
 if os.environ.get('SH_ELF_BIN'):tc=Path(os.environ['SH_ELF_BIN'])
 else:
  sys.path.insert(0,str(P.parent/'phase252/tools'))
  from toolchain import resolve_toolchain
  tc=resolve_toolchain()
 out.mkdir(parents=True,exist_ok=True)
 def assemble(name):
  obj=out/(name+'.o')
  subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-c',P/(name+'.S'),'-o',obj],check=True)
  lst=subprocess.check_output([tc/'sh-elf-objdump.exe','-dr',obj])
  assert b'R_SH_' not in lst
  (out/(name+'.lst')).write_bytes(lst)
  subprocess.run([tc/'sh-elf-objcopy.exe','-O','binary','-j','.text',obj,out/(name+'.code')],check=True)
  return (out/(name+'.code')).read_bytes()
 d=bytearray(raw)
 changes=[]
 def put(a,b,c,role):
  i=a-B
  assert b==d[i:i+len(b)]==raw[i:i+len(b)] and len(b)==len(c)>0
  d[i:i+len(c)]=c
  changes.append(dict(address=hex(a),size=len(c),name=role,changed=sum(x!=y for x,y in zip(b,c))))
 def word(a,b,c,role):put(a,struct.pack('<I',b),struct.pack('<I',c),role)
 for name,base,sha in [
  ('reserve',0x91c5c80,'0f782374781e331e1511e2f4f964d01d600ff6416ed59b0b2387b061340b4c9d'),
  ('anlz',0x91c5d00,'6eb55ae03956ec93d42e5c07cab36b9144e7892f6012aa780ea03e7ab196e321'),
  ('entry',0x91c5f00,'99dd506bf49632e3204fc16df35ae0a7b12520b3d55baa8d989e82cb68ebcb1f')]:
  data=assemble(name)
  assert H(data)==sha and base+len(data)<=0x91c6000
  put(base,bytes([255])*len(data),data,name)
 word(0x8d033d8,0x8e1d954,0x91c5c80,'ANLZ tag allocation failure')
 word(0x8b74460,0x8b725f4,0x91c5ca4,'USB and LINK menu allocation failure')
 word(0x8d02a3c,0x8d0555a,0x91c5d00,'refresh working copy on extension cache hit')
 word(0x8d02a44,0x8d048de,0x91c5d62,'retain matching track data before replacing cached record')
 word(0x8d04630,0x8c54d44,0x91c5f00,'rollback incomplete cache insert')
 word(0x8d0507c,0x8c54d72,0x91c5f4c,'keep embedded working record during rollback')
 put(0x91c472a,'09'.encode('utf-16le'),'10'.encode('utf-16le'),'MAIN 3.10 TEST')
 assert len(d)==len(raw) and d[0x1300000:]==raw[0x1300000:]
 meta=dict(app=H(d),base=H(raw),edits=changes,bytes=len(d),hardware=False)
 for k,v in [('candidate_application.bin',d),('LAB.json',json.dumps(meta,indent=2).encode())]:
  f=out/k
  if f.exists() and f.read_bytes()!=v:raise ValueError(str(f))
  f.write_bytes(v)
 print(H(d),sum(c['changed'] for c in changes))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
