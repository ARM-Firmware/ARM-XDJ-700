"""ARM XDJ-700 3.11 TEST. Incremental build from the exact 3.10 RAW. GPL-3.0."""
from pathlib import Path
import hashlib,json,os,struct,subprocess,sys
P=Path(__file__).resolve().parent
BASE='1cc7e13875dbc1f5599e9abcb46caabbb2ae6cc2e907e7df12d666778f625a28'
B=0x8000000
G=0x91c5920
LIMIT=65535
def H(data):return hashlib.sha256(data).hexdigest()
def w(i):return struct.pack('<I',i)
def grid(raw,out):
 tc=Path(os.environ['SH_ELF_BIN'])
 obj=out/'grid311.o'
 subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-c',P/'grid311.S','-o',obj],check=True)
 lst=subprocess.check_output([tc/'sh-elf-objdump.exe','-dr',obj])
 assert b'R_SH_' not in lst
 (out/'grid311.lst').write_bytes(lst)
 subprocess.run([tc/'sh-elf-objcopy.exe','-O','binary','-j','.text',obj,out/'grid311.code'],check=True)
 b=(out/'grid311.code').read_bytes()
 assert H(b)=='15a7a6337abe8dce23c13dcfd263708dac188782d67a15e9a1d61413a8946439' and G+len(b)<=0x91c5c00
 for off,label in [(0,'receive'),(0x90,'no_legacy'),(0x94,'emergency'),(0x108,'dispose'),(0x144,'other_free'),(0x1a8,'deduplicate')]:
  assert ('%08x <%s>:'%(off,label)).encode() in lst
 hx=bytes.fromhex
 return [
  (G,b'\xff'*len(b),b,'DB response, emergency grid ownership and retirement'),
  (0x801c7c8,hx('224f7ce0ee0407d0'),hx('01d02b400900')+b'\x09\x00','receive entry'),
  (0x801c7d0,hx('0b400900'),w(G),'receive destination'),
  (0x801c912,hx('560d'),hx('0900'),'defer analysis PREVIEW metadata until grid readiness'),
  (0x8051790,w(0xffffff)+w(4096),w(LIMIT)*2,'dynamic count and hard refusal limit'),
  (0x80516ce,hx('00e0061b32d117500170'),hx('01d02b400900')+w(G+0x94),'claim reserve on allocation failure'),
  (0x80517b4,w(0x804eee8),w(G+0x90),'never overwrite the last-use cache'),
  (0x8051822,hx('436b1ed120ec1038068916500820038912504030008b00eb104cf48f2071'),hx('01d02b400900')+w(G+0x1a8)+hx('0900')*10,'transfer DB ownership on immediate reuse'),
  (0x80518ac,w(0x8c52942),w(G+0x108),'retire reserve via existing sweep'),
  (0x8051998,w(0x8c52942),w(G+0x144),'ignore late release of reserved memory')]
def build(source,out,partial=False):
 raw=source.read_bytes()
 if not __debug__ or H(raw)!=BASE:raise ValueError('ARM 3.10 TEST required')
 assert out.resolve()!=source.parent.resolve()
 out.mkdir(parents=True,exist_ok=True)
 d=bytearray(raw)
 changes=[]
 parts=grid(raw,out)
 if not partial:
  import jump311
  parts.extend(jump311.edits(raw))
  parts.append((0x91c472c,b'0\0',b'1\0','MAIN 3.11 TEST'))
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
 meta=dict(app=H(d),base=H(raw),edits=changes,bytes=len(d),hardware=False,partial=partial)
 for k,v in [('candidate_application.bin',d),('LAB.json',json.dumps(meta,indent=2).encode())]:
  f=out/k
  if f.exists() and f.read_bytes()!=v:raise ValueError(str(f))
  f.write_bytes(v)
 print(H(d),sum(c['changed'] for c in changes))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]),'--grid-only' in sys.argv)
