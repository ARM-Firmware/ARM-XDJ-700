"""Audit only the one MAIN distributed to the owner, including negative samples."""
from container_lab import *
import binascii
image_hash='8435757536110bf90f16e0d4ce1643e45adfb21f0e90d4ecd86cffde7cd5cdb9'
upd_hash='41def26d45840db3d3c9eead90e26a9736b55d127cbd91db3ccb752d3bc206d0'
sys.path.insert(0,str(V/'tools'))
from verify_pe18_container import _records,_packed
def checked(data):
 if len(data)!=18605112:raise ValueError('size')
 if data[:32]!=b'XDJ-700     MAINVer3.09\0       0':raise ValueError('model or version')
 if b'XDJ-700     PANL' in data:raise ValueError('panel')
 if binascii.crc_hqx(data[:-2],0)!=int.from_bytes(data[-2:],'little'):raise ValueError('CRC16')
 image,records,layout=_records(data,0x770000)
 assert len(records)==238528 and len(image)==7764416
 assert image==(dest/'MAIN_proposed_image.bin').read_bytes()
 restored,stats=_packed(image,20368432)
 assert stats['checksum_valid'] and H(restored)==image_hash==H(raw)
 assert restored==raw==(cp/'candidate_application.bin').read_bytes()
 assert H(data)==upd_hash
 return {'raw':H(restored),'upd':H(data),'exact':True,'records':len(records),'crc16':layout['crc16']}
def negative():
 data=(dest/'MAIN_proposed_component.bin').read_bytes()
 report=checked(data)
 report['rejected']={}
 def crc(x):return x[:-2]+binascii.crc_hqx(x[:-2],0).to_bytes(2,'little')
 for desc,sample,expected in [
 ('short',data[:-1],'size'),('long',data+b'\x00','size'),
 ('model',crc(b'Z'+data[1:]),'model or version'),
 ('revision',crc(data[:22]+b'0'+data[23:]),'model or version'),
 ('component',data[:183]+bytes([data[183]^1])+data[184:],'CRC16'),
 ('recoded',crc(data[:100]+(b'A' if data[100]!=65 else b'B')+data[101:]),'S-record checksum'),
 ('panel',crc(data[:96]+b'XDJ-700     PANL'+data[112:]),'panel')]:
  try:checked(sample)
  except ValueError as exc:
   assert str(exc)==expected,(exc,desc)
   report['rejected'][desc]=str(exc)
  else:raise AssertionError(desc)
 (P/'qa/standalone309.json').write_text(json.dumps(report,indent=2))
 print(report)
if __name__=='__main__':negative()
