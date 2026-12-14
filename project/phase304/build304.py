"""Build the 3.04 layout delta from the exact unpacked 3.03 application.
No re-link, new resource, or run-time work. Input must be the verified base.
"""
from pathlib import Path
import hashlib, json, struct, sys
BASE='6afe37ee4c03c1a5908290b2a412da070f3d4ada0c8f601752e3529335ded279'
def digest(data):return hashlib.sha256(data).hexdigest()
def get16(d,a):return struct.unpack_from('<H',d,a-0x8000000)[0]
def build(source,out):
 raw=source.read_bytes()
 if len(raw)!=20368432 or digest(raw)!=BASE:raise ValueError('Expected unpacked ARM MAIN 3.03 TEST')
 work=bytearray(raw)
 # Position of the existing 72px selector (68 visible pixels, 2px padding).
 # GATE and REV both start at screen x=18. Touch follows the 72px surface.
 x=18-2
 edits=[]
 def word(a,v,w,role):
  if get16(raw,a)!=v or get16(work,a)!=v:raise ValueError(hex(a))
  struct.pack_into('<H',work,a-0x8000000,w)
  edits.append(dict(address=hex(a),before=hex(v),after=hex(w),role=role))
 word(0x91be886,0xe10c,0xe100|x,'create(selector) mov #16,r1')
 word(0x91bf36e,0x78f4,0x7800|(-x&255),'hit(selector) add #-16,r8')
 word(0x91c472c,ord('3'),ord('4'),'MAIN 3.04 TEST')
 if work[0x11c471c:0x11c4738].decode('utf-16le')!='MAIN 3.04 TEST':raise ValueError('version')
 if out.resolve()==source.parent.resolve():raise ValueError('Output in input folder')
 out.mkdir(parents=True,exist_ok=True)
 report=dict(base=BASE,app=digest(work),bytes=len(work),edits=edits,machine='SH4 LE',static_bytes=0,hardware=False)
 for name,data in [('candidate_application.bin',work),('LAB.json',json.dumps(report,indent=2).encode())]:
  path=out/name
  if path.exists():
   if path.read_bytes()!=data:raise FileExistsError(path)
  else:path.write_bytes(data)
 print(report)
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
