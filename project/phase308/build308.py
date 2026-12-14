"""Incremental, hash-pinned MAIN 3.08 TEST. SH4 local playlist row filter."""
from pathlib import Path
import hashlib,sys,os,json,subprocess
P=Path(__file__).resolve().parent
def H(data):return hashlib.sha256(data).hexdigest()
def build(source,out):
 raw=source.read_bytes()
 if not __debug__ or H(raw)!='0c9cbee6877bdde114995b4c87c7bebcd9602a80a6b65303dff7152e0cb5d9e2':raise ValueError('ARM 3.07 TEST required')
 assert out.resolve()!=source.parent.resolve()
 if os.environ.get('SH_ELF_BIN'):tc=Path(os.environ['SH_ELF_BIN'])
 else:
  sys.path.insert(0,str(P.parent/'phase252/tools'))
  from toolchain import resolve_toolchain
  tc=resolve_toolchain()
 out.mkdir(parents=True,exist_ok=True)
 obj=out/'played.o'
 subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-c',P/'played.S','-o',obj],check=True)
 lst=subprocess.check_output([tc/'sh-elf-objdump.exe','-dr',obj])
 assert b'R_SH_' not in lst and b'00000000 <played>' in lst
 (out/'played.lst').write_bytes(lst)
 subprocess.run([tc/'sh-elf-objcopy.exe','-O','binary','-j','.text',obj,out/'played.code'],check=True)
 code=(out/'played.code').read_bytes()
 assert not any(code[32:200]) and code[200:202]==b'\x09\0'
 d=bytearray(raw)
 changes=[]
 def put(a,b,c,role):
  i=a-0x8000000
  assert b==d[i:i+len(b)]==raw[i:i+len(b)] and len(b)==len(c)>0
  d[i:i+len(c)]=c
  changes.append(dict(address=hex(a),size=len(c),name=role,changed=sum(x!=y for x,y in zip(b,c))))
 put(0x92a1c3e,bytes.fromhex('10600488058910602f88028910605a885a8b409101e24c3111611d6126315389'),code[:32],'include played row variants')
 put(0x91c472c,b'7\0',b'8\0','MAIN 3.08 TEST')
 assert len(d)==len(raw)
 meta=dict(app=H(d),base=H(raw),edits=changes,bytes=len(d),hardware=False)
 for k,v in [('candidate_application.bin',d),('LAB.json',json.dumps(meta,indent=2).encode())]:
  f=out/k
  if f.exists() and f.read_bytes()!=v:raise ValueError(str(f))
  f.write_bytes(v)
 print(H(d),sum(c['changed'] for c in changes))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))

