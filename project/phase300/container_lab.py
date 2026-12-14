"""Internal packaging checks. No file usable as an update is distributed by this step."""
from regress import *
dest=V/'analysis/package300'
def lab():
 protect()
 assert (js(V/'suite.json')['tests']==dict.fromkeys(tasks,0) and js(V/'suite.json')['raw']==H(raw))
 assert all((out/(name+'.log')).read_text(encoding='utf-8').rstrip().endswith(expect) for name,expect in [('verify_arm_gate','18/18'),('arm_check8','260/260')])
 assert raw==(P/'qa/armb/candidate_application.bin').read_bytes()==(cp/'candidate_application.bin').read_bytes()
 for fld in ['arma','armb']:
  check=P/'qa'/fld
  assert js(check/'LAB.json')['app']==H(raw)
  assert (check/'measure.lzss').read_bytes()==(app.parent/'measure.lzss').read_bytes()
 # 2.52 had a smaller *project* budget. Reserve at least seven unused
 # sectors before 0x7e0000. Apply only to the fixture and the offline packer.
 vpath=V/'tools'
 bsrc=A/'baseline_199/XDJ700.UPD'
 shutil.copyfile(bsrc,V/'baseline_199/XDJ700.UPD')
 translate(A/'tools/container252.py',vpath/'container300.py',[
 ('2.52','3.00'),('0x740000','0x770000'),('raw252.txt','raw300.txt'),('full252_c','full300'),('full252_d','rebuild300'),('package252','package300')])
 (V/'analysis/raw300.txt').write_text(H(raw))
 translate(A/'tools/test_loader252.py',vpath/'test_loader300.py',[('from container252','from container300'),('2.52','3.00')])
 translate(A/'tests/container/native_menu242.c',V/'tests/container/native_menu242.c',[('0x740000u','0x770000u')])
 translate(A/'tools/negative252.py',vpath/'negative300.py',[('container252','container300'),('package252','package300'),('full252_c','full300')])
 for arm,target in [('arma',cp),('armb',V/'checkpoints/rebuild300')]:
  target.mkdir(exist_ok=True,parents=True)
  check=P/'qa'/arm
  if arm=='armb':shutil.copyfile(check/'candidate_application.bin',target/'candidate_application.bin')
  shutil.copyfile(check/'measure.lzss',target/'menu.lzss')
 sys.path.insert(0,str(vpath))
 import container300 as c
 c.check_loader()
 assert c.area((cp/'menu.lzss').stat().st_size)<=c.LIMIT and c.SEPARATION-c.LIMIT>=7*65536
 c.stage()
 import negative300
 negative300.main()
 # Check actual component again against 1.15, including boot and S-records.
 verify=X/'lib/xdjtools/verify_upd.py'
 translate(verify,verify.with_name('arm_verify_upd.py'),[
 ('sm[0][:32] == so[0][:32]',"sm[0][:32] == so[0][:19]+b'3.00'+so[0][23:32] and so[0][19:23]==b'1.15'"),
 ('MAIN header unchanged','MAIN header changed only for ARM version')])
 run(verify.with_name('arm_verify_upd.py'),O,dest/'MAIN_proposed_component.bin',app,root/'tools')
 import test_loader300
 print(test_loader300.run(cp,dest,True))
 protect()
if __name__=='__main__':lab()
