"""ARM XDJ-700 3.12 TEST. Incremental build from the exact 3.11 application. GPL-3.0."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
P=Path(__file__).resolve().parent
BASE='cbc72831bc9e70b04723e7bbcc82744e40b2280c929d5b375de23d605e482b93'
B=0x8000000
def H(data):return hashlib.sha256(data).hexdigest()
def build(source,out):
 raw=source.read_bytes()
 if not __debug__ or H(raw)!=BASE:raise ValueError('ARM 3.11 TEST required')
 assert out.resolve()!=source.parent.resolve()
 out.mkdir(parents=True,exist_ok=True)
 d=bytearray(raw)
 hx=bytes.fromhex
 assert raw[0x516f8:0x51706]==hx('00e0051cc3661c76661c8453a362')
 assert raw[0x51728:0x51734]==hx('222621162216231624167360')
 tc=Path(os.environ['SH_ELF_BIN'])
 obj=out/'grid312.o'
 subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-c',P/'grid312.S','-o',obj],check=True)
 lst=subprocess.check_output([tc/'sh-elf-objdump.exe','-dr',obj])
 assert b'R_SH_' not in lst
 (out/'grid312.lst').write_bytes(lst)
 subprocess.run([tc/'sh-elf-objcopy.exe','-O','binary','-j','.text',obj,out/'grid312.code'],check=True)
 chunk=(out/'grid312.code').read_bytes()
 assert chunk==hx('3661366436651226366141165216131604161042f48f147604a022260900090009002226')
 assert chunk[-2:]==raw[0x51728:0x5172a]
 parts=[(0x8051706,hx('36600226047636600226047636600226047636600226047600e0022604761042ee8b'),chunk[:-2],'gc_own: single stride with zero extension'),
        (0x91c472c,b'1\0',b'2\0','MAIN 3.12 TEST')]
 changes=[]
 covered=set()
 for a,b,c,role in parts:
  i=a-B
  assert 0<=i<len(raw) and len(c)==len(b)>0 and raw[i:i+len(b)]==b,(hex(a),role)
  span=set(range(i,i+len(b)))
  assert not covered.intersection(span)
  covered.update(span)
  d[i:i+len(c)]=c
  changes.append(dict(address=hex(a),size=len(c),name=role,changed=sum(x!=y for x,y in zip(b,c)),sha=H(c)))
 assert len(d)==len(raw) and d[0x1300000:]==raw[0x1300000:]
 meta=dict(app=H(d),base=H(raw),edits=changes,bytes=len(d),hardware=False,partial=False)
 for k,v in [('candidate_application.bin',d),('LAB.json',json.dumps(meta,indent=2).encode())]:
  f=out/k
  if f.exists() and f.read_bytes()!=v:raise ValueError(str(f))
  f.write_bytes(v)
 print(H(d),sum(c['changed'] for c in changes))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
