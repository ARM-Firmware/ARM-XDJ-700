"""Independent streaming digest computed from the preserved 3.10 records and LZSS."""
from pathlib import Path
import binascii,hashlib,struct,json
P=Path(__file__).resolve().parent
def reference():
 before=(P/'safe/XDJ700M.UPD').read_bytes()
 assert hashlib.sha256(before).hexdigest()=='34bde5aab82b36a1d3546d08cbf994558d8acedda92db195c33cd5fe3acfefb0'
 data=(P/'qa/armb/measure.lzss').read_bytes()
 assert hashlib.sha256(data).hexdigest()=='6ed3495dd45e0b4cf22f41e9b1183d40fbc181b9a66cb0e57bb6b2e850e8531b'
 start=before.index(b'S224040000')
 records=before[32:start].count(b'\r\n')
 tail=before[-18:-2]
 assert tail==b'S705A00000005A\r\n'
 digest=hashlib.sha256()
 length=crc=0
 def consume(v):
  nonlocal length,crc
  length+=len(v)
  digest.update(v)
  crc=binascii.crc_hqx(v,crc)
 consume(before[:21]+b'11'+before[23:start])
 block=len(data).to_bytes(4,'little')+data
 block+=(sum(block)%65536).to_bytes(2,'little')
 extent=0x40000+32*((len(block)+63+31)//32)
 for i in range(0,extent-0x40000,32):
  header=struct.pack('>I',0x24040000+i)
  packet=header+block[i:i+32].ljust(32,b'\xff')
  consume(b'S2'+binascii.hexlify(packet+bytes([~sum(packet)&255])).upper()+b'\r\n')
  records+=1
 consume(tail)
 digest.update(struct.pack('<H',crc))
 return dict(sha=digest.hexdigest(),size=length+2,extent=extent,records=records+1,crc=crc)
if __name__=='__main__':print(reference())
