"""Independent streaming digest computed from the preserved 3.06 records and LZSS."""
from pathlib import Path
import binascii,hashlib,struct,json
P=Path(__file__).resolve().parent
def reference():
 before=(P/'safe/XDJ700M.UPD').read_bytes()
 assert hashlib.sha256(before).hexdigest()=='ab458431c86b0cd901bdcc4c1ff38f2990bf10d1f342614c444818a468eee87e'
 data=(P/'qa/armb/measure.lzss').read_bytes()
 assert hashlib.sha256(data).hexdigest()=='45a63c7634e9ee164f8d78bcebca3e575aa0bf8c94a20e47d44a14b234c3ed98'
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
 consume(before[:22]+b'7'+before[23:start])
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
