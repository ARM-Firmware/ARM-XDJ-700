from pathlib import Path
import shutil
P=Path(__file__).resolve().parent
O=P.parent/'phase308'
for n in ('native303','route303','link303','extra308','cells_test','real_page','selection','replay308','events','bridge308','mixed308','played_test','proof308','prepare308'):
 t=(O/(n+'.py')).read_text(encoding='utf-8').replace('3.08','3.09').replace('full308','full309').replace('package308','package309').replace('308.py','309.py').replace('Playlist_308','Playlist_309')
 if n=='played_test':
  t=t.replace("('prior',P/'safe/candidate_application.bin')","('control307',O307),('prior',P/'safe/candidate_application.bin')").replace("('prior','trial')","('control307','prior','trial')").replace("if label=='prior'","if label=='control307'")
  assert 'O307' in t
  t="from pathlib import Path\nO307=Path(__file__).resolve().parent.parent/'phase308/safe/candidate_application.bin'\n"+t
 (P/(n.replace('308','309')+'.py')).write_text(t,encoding='utf-8')
for file in O.glob('*.c'):
 if file.name=='link303.c':
  t=file.read_text(encoding='utf-8')
  assert t.count("base==0x4000000?'2':'8'")==1
  (P/file.name).write_text(t.replace("base==0x4000000?'2':'8'","base==0x4000000?'2':'9'"),encoding='utf-8')
 else:shutil.copyfile(file,P/file.name)
s=P/'prepare309.py'
with s.open('a',encoding='utf-8') as f:
 f.write("""
path=P/'regress.py'
t=path.read_text(encoding='utf-8')
assert t.count("'0x080f9384,'")==1
t=t.replace("'0x080f9384,'","'0x080f9384,0x080f9e70,0x080f9e74,0x080f9e78,0x080f9e7c,'")
t=t.replace('def prepare():','''def prepare():
 assert raw[0xf9e70:0xf9e80].hex()=='a45383673837723ef08dec33ed8b04c8'
 assert raw[0xf9e5a:0xf9e60].hex()=='341d4faf0900'
''')
path.write_text(t,encoding='utf-8')
""")
