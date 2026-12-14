"""Parse the standalone MAIN with the stock XDJ700M.UPD selector (3). No flash calls."""
from container_lab import *
import binascii
def audit():
 protect()
 p=dest/'single'
 p.mkdir(exist_ok=True)
 d=(dest/'MAIN_proposed_component.bin').read_bytes()
 loader=(V/'tests/container/loader.bin').read_bytes()
 assert H(loader)=='ef2e0aaabb2400bd7938ac0c2d737545db276f53ba257a12ed83063eed0cf9a2'
 assert loader[0x13696:0x136a2]==b'XDJ700M.UPD\0'
 assert loader[0x136bd+34:0x136bd+51]==b'XDJ-700     MAIN\0'
 assert U(loader,0x802b6f8)==0xa80136bd and U(loader,0x8034bb8)==0xa8013730
 assert d[:32]==b'XDJ-700     MAINVer3.08\0       0' and b'XDJ-700     PANL' not in d
 assert d== (dest/'proposed_container.bin').read_bytes()[17:17+len(d)]
 assert binascii.crc_hqx(d[:-2],0)==int.from_bytes(d[-2:],'little')
 sys.path.insert(0,str(V/'tools'))
 import container300 as ck
 from verify_pe18_container import _records,_packed
 image,records,layout=_records(d,ck.LIMIT)
 verified,stats=_packed(image,len(raw))
 assert verified==raw and image==(dest/'MAIN_proposed_image.bin').read_bytes()
 assert ck.area(stats['compressed_bytes'])==len(image) and len(d)<20*1024*1024-8
 (p/'MAIN_proposed_component.bin').write_bytes(d)
 translate(V/'tests/container/native_menu242.c',V/'tests/container/native_single.c',[
 ('W(0x08034bb8u)=0x08013730u;', 'W(0x08034bb8u)=0x08013730u;W(0x0802b6f8u)=0x080136bdu;'),
 ('T(((int(*)(unsigned,unsigned))0x0802b5bau)(5u,CONTROL+32u)==1);', 'T(((int(*)(unsigned,unsigned))0x0802b5bau)(3u,COMPONENT)==1);'),
 ('T(W(0x08175e58u+296u)==length);T(W(0x08175e58u+440u)==W(CONTROL+20u));', '''T(W(CONTROL+20u)==0);T(length==W(CONTROL+16u));
 T(((int(*)(unsigned,unsigned))0x0802b5bau)(4u,COMPONENT)==-1);
 T(((int(*)(unsigned,unsigned))0x0802b5bau)(3u,COMPONENT+1u)==-1);''')])
 script=(V/'tools/test_loader300.py').read_text()
 i=script.index('    base =');j=script.index('    loader =',i)
 script=script[:i]+'''    main_path=proposal / 'MAIN_proposed_component.bin'
    main=proposed=main_path.read_bytes()
    raw=(candidate / 'candidate_application.bin').read_bytes()
    from verify_pe18_container import _packed
    image,rec,_=_records(main,LIMIT)
    decoded,stats=_packed(image,len(raw))
    assert raw==decoded
    receipt={'packed':stats}
'''+script[j:]
 for old,new in [('prefix_length = 17','prefix_length = 0'),('native_menu242.c','native_single.c'),('physical alias of ctype table','physical aliases of ctype and component name tables')]:
  assert old in script
  script=script.replace(old,new)
 (V/'tools/loader_single.py').write_text(script)
 import loader_single
 receipt=loader_single.run(cp,p,True)
 assert receipt['upd_sha256']==H(d) and receipt['candidate_sha256']==H(raw)
 assert (p/'native_staging.bin').read_bytes()==(dest/'native_staging.bin').read_bytes()
 receipt.update(file='XDJ700M.UPD',size=len(d),crc16=layout['crc16'],records=len(records),extent=len(image),margin=ck.SEPARATION-len(image),same_as_full_staging=True,panel=False,hardware=False)
 (p/'MAIN_ONLY.json').write_text(json.dumps(receipt,indent=2))
 print(receipt)
if __name__=='__main__':audit()
