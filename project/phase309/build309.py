"""Incremental ARM 3.09 TEST build from the exact 3.08 application. GPL-3.0."""
from pathlib import Path
import hashlib,sys,os,json,subprocess,struct
P=Path(__file__).resolve().parent
BASE='136f8a10d9e83295a6f013a840718abfd145b4a3bb8e57566daeabfb7c9c5f9a'
B=0x8000000
def H(data):return hashlib.sha256(data).hexdigest()
def build(source,out):
 raw=source.read_bytes()
 if not __debug__ or H(raw)!=BASE:raise ValueError('ARM 3.08 TEST required')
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
 def blank(a,c,role):
  assert 0x91c5a00<=a<a+len(c)<=0x91c6000
  put(a,b'\xff'*len(c),c,role)
 assert raw[0x11c5914:0x11c6000]==b'\xff'*0x6ec
 assert struct.unpack_from('<I',raw,0x11c4718)[0]==24
 # A data-only native parameter change keeps the factory branch and wait loop.
 put(0x8d78f10,b'\x32\xe1',b'\x21\xe1','GUI normal period in ms')
 put(0x8db697e,b'\x32\xe4',b'\x21\xe4','GUI timer increment in ms')
 code=assemble('display')
 assert len(code)==48
 blank(0x91c5c00,code,'minimum interval between actual flips')
 blank(0x91c5c40,bytes(4),'one private LCD cooldown word')
 put(0x8d78b22,bytes.fromhex('426001880a8b04e600e1'),struct.pack('<HHHI',0xd101,0x412b,9,0x91c5c00),'after LCD frame acknowledge')
 # 700EVO 1.0.2 deck context correction, restricted to GRID fields.
 # Keep ARM's resident addresses, transport and allocation routines.
 grid=assemble('grid')
 assert len(grid)==40 and grid[-4:]==struct.pack('<I',0x8051624)
 assert not any(raw[0x1c7e0:0x1c812])
 put(0x801c7c8,bytes.fromhex('224f7ce0ee0403d00b4009000365264f0b00090024160508')+bytes(16),grid,'preserve DB grid offset after conversion or cache hit')
 put(0x801c930,b'\x0d\x69',b'\x0f\x69','read signed grid corrections')
 put(0x8004a96,b'\x2c\x70',b'\x40\x70','confirmed grid offset from XDJ-700 deck layout')
 for site in [0x8034a54,0x802d914]:
  put(site,b'\x7c\x70',b'\x54\x70','clear deck grid on load, not adjacent memory')
 phase=assemble('phase')
 assert phase[:2]==raw[0xf9e5a:0xf9e5c] and len(phase)==36
 put(0x80f9e70,bytes.fromhex('a45783637833323ef08940af841a'),phase[22:],'preserve phase remainder between LINK updates')
 put(0x91c472c,b'8\0',b'9\0','MAIN 3.09 TEST')
 assert len(d)==len(raw) and d[0x1300000:]==raw[0x1300000:]
 meta=dict(app=H(d),base=H(raw),edits=changes,bytes=len(d),hardware=False)
 for k,v in [('candidate_application.bin',d),('LAB.json',json.dumps(meta,indent=2).encode())]:
  f=out/k
  if f.exists() and f.read_bytes()!=v:raise ValueError(str(f))
  f.write_bytes(v)
 print(H(d),sum(c['changed'] for c in changes))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
