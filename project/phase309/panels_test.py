"""Verify live Shortcut dispatch, including the Filter chain and the two remaining Phase tiles."""
from regress import *
def verify_panels():
 src=SC/'test_arm_touch.py'
 t=src.read_text(encoding='utf-8')
 q=js(sy(app.parent/'shortcut.bin'))
 assert q['PM_STACKED']==0 and len(q['QUICK'])==9 and q['OPT_Q0']==5
 for i,v in enumerate((0,1,0,1,2,0,1,0,1)):
  assert struct.unpack_from('<IBBBB',raw,q['OPTS']+8*i-B)==(i,v,4,0,0)
 assert b'TYPE 3' not in raw and 'TYPE 3'.encode('utf-16le') not in raw
 assert U(raw,TOUCH)==0x9230bb4 and U(raw,0x80614d0)==0x929fe70
 # The Type 3 getter was removed. Its former address is now data owned by Hot Cue.
 i=t.index('pm_get=struct.unpack_from(')
 j=t.index('groups={}',i)
 t=t[:i]+'assert syms["PM_STACKED"]==0 and len(QT)==9\n'+t[j:]
 for old,new in [('HERE = os.path.dirname(os.path.abspath(__file__))','HERE = '+repr(str(SC))),
 ("sys.argv[1] + '.syms.json'",repr(sy(app.parent/'shortcut.bin'))),('entry==0x9232bb4','entry==0x9230bb4'),
 ('0x091c4804','0x091c5400'),('rows=[0,0,0,3,3,3','rows=[0,0,3,3,3'),('choices=[0,1,2,0,1,2','choices=[0,1,0,1,2'),
 ('k in range(10)]+[(BLUE','k in range(9)]+[(BLUE')]:
  assert old in t,old
  t=t.replace(old,new)
 check=app.parent/'arm_shortcut_check.py';check.write_text(t,encoding='utf-8')
 run(check,app,'--chain')
if __name__=='__main__':verify_panels()
