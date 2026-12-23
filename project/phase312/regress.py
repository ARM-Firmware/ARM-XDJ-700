"""Run retained SH4 regression scenarios on the integrated 3.12 lab RAW."""
import sys,os,subprocess
from pathlib import Path
via=Path(__file__).resolve().parents[1]/'phase300'
sys.path.insert(1,str(via))
from compose import *
P=Path(__file__).resolve().parent
out=P/'qa/logs'
out.mkdir(parents=True,exist_ok=True)
def run(script,*args,log=None,**env):
 env.update(C6XDIS=str(via/'deps/c6xdis_raw.exe'),PYTHONPATH=str(via/'deps'),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
 r=subprocess.run([sys.executable,'-B',script,*args],cwd=script.parent,env={**os.environ,**{k:str(v) for k,v in env.items()}},stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (out/((log or script.stem)+'.log')).write_bytes(r.stdout)
 print(script.name,r.stdout[-(1400 if r.returncode else 200):].decode(errors='replace').strip(),flush=True)
 r.check_returncode()

import re
from concurrent.futures import ThreadPoolExecutor
app=P/'qa/arma/candidate_application.bin'
tag=H(app.read_bytes())[:10]
V=P/'qa'/('native_'+tag)
cp=V/'checkpoints/full312'
raw=app.read_bytes()
rec=U(raw,0x8dd2db8)
tasks={
 'link':'tools/test_no_stack_link.py --label link',
 'touch':'tests/performance/run_touch12.py --checkpoint full312 --label touch',
 'jump':'tests/performance/run_native_jump.py --checkpoint full312 --label jump',
 'bpm':'tools/test_stacked_bpm.py full312 decimals',
 'utility':'tools/test_p200_utility.py --checkpoint full312 --label utility',
 'retained':'tests/run_retained.py --checkpoint full312 --label retained3',
 'phase_jog':'tools/test_stacked_phase.py --checkpoint full312 --label jog --kind jog',
 'phase_ui':'tools/test_stacked_phase.py --checkpoint full312 --label ui --kind ui',
 'paint':'tests/wave_handoff/run_native_paint.py paint_300 full312',
 'handoff':'tests/wave_handoff/run_commit.py --checkpoint full312 --label handoff',
 'pitch':'tools/goal252.py --checkpoint full312 --label pitch4',
 'hold':'tools/hold252.py --checkpoint full312 --label hold4',
 'pitch_hand':'tools/handoff252.py --checkpoint full312 --label hand4',
 'stable':'tools/stability252.py --checkpoint full312 --label stable',
 'noise':'tools/field252.py --label full312 --out noise'
}
def prepare():
 assert raw[0xf9e70:0xf9e80].hex()=='a45383673837723ef08dec33ed8b04c8'
 assert raw[0xf9e5a:0xf9e60].hex()=='341d4faf0900'

 assert raw==(P/'qa/armb/candidate_application.bin').read_bytes() and js(app.parent/'LAB.json')['app']==H(raw)
 V.mkdir(parents=True,exist_ok=True)
 cp.mkdir(parents=True,exist_ok=True)
 for k in ('tools','tests','source','experiments','analysis/integration','analysis/render_reference_182','baseline_199','checkpoints/full244_a','checkpoints/sol204_a','checkpoints/clean234_a'):
  shutil.copytree(A/k,V/k,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.UPD','*.lzss','__pycache__','*.pyc'))
 for n in ('astra_precision','bpm_renderer199'):(V/'analysis'/n).mkdir(exist_ok=True)
 m=js(C/'clean234_a/MANIFEST.json')
 m['symbols']['p200_utility_table']=hex(TABLE)
 for k in ('p208_precision_ratio','fine245','digits245','apply245'):m['symbols'][k]=js(orig/'MANIFEST.json')['symbols'][k]
 m.update(candidate_sha256=H(raw),candidate_bytes=len(raw),menu_table=hex(rec),utility_rows=24,append=dict(start=hex(0x91bd7a0),bytes=len(raw)-0x11bd7a0,sha256=H(raw[0x11bd7a0:])))
 (cp/'MANIFEST.json').write_text(json.dumps(m,indent=2))
 (cp/'candidate_application.bin').write_bytes(raw)
 shutil.copyfile(C/'clean234_a/symbols.txt',cp/'symbols.txt')
 (V/'analysis/raw252.txt').write_text(H(raw))
 def replace(path,changes):
  t=(A/path).read_text()
  for a,b in changes:
   assert a in t,a
   t=t.replace(a,b)
  (V/path).write_text(t)
 replace('tools/test_no_stack_link.py',[(BASE,H(raw)),('checkpoints/clean234_a','checkpoints/full312')])
 replace('tools/test_stacked_phase.py',[('0x080f9a0c,0x080f9a14,0x080f9f74','0x080f9384,0x080f9e70,0x080f9e74,0x080f9e78,0x080f9e7c,')])
 replace('tools/test_p200_utility.py',[('assert count in (21, 22)','assert count==24')])
 replace('tests/p200_utility_integration.c',[('EXPECTED_ROWS == 22','EXPECTED_ROWS == 24'),('MAIN 2.34 TEST','MAIN 3.12 TEST')])
 replace('tools/field252.py',[('MAIN 2.52 TEST','MAIN 3.12 TEST'),('H(0x091c472a)==53','H(0x091c4726)==51')])
 replace('tests/run_retained.py',[("'candidate_elf_sha256':sha(B/'extension.elf')","'components':'integrated RAW without a monolithic ELF'")])
 # SH4 GDB has only a flat segment. Represent the same physical pixel RAM.
 assert U(raw,0x9299978)==0xa952d400
 replace('tests/wave_handoff/native_paint_support.h',[('static void handoff_setup(void){','static void handoff_setup(void){ C(W(0x09299978u),0xa952d400u); W(0x09299978u)=0x0952d400u;')])
 # Model the same two device endpoints after the actual EVO shims and mirror.
 assert [U(raw,k) for k in (0x8d36c1c,0x8d36f0c,0x8051ab8,0x8051af4,0x8051300,0x8051304,0x8051308)]==[0x8051a84,0x8051ac0,0x80016c8,0x8004800,0x9d24dc4,0x8bec298,0x8c06390]
 for path in ('tools/test_precision_handoff208.py','tools/handoff252.py'):
  replace(path,[('0x08be9054','0x080016c8'),('0x08bebbb0','0x08004800')])
 for path in ('tests/p208_precision_handoff.c','tests/handoff245.c'):
  replace(path,[('committed_rate=W(0x09d24dc8);','C(W(0x08bec29c)==W(0x09d24dc8));C(B(0x08bec299)==B(0x09d24dc5));committed_rate=W(0x08bec29c);'),('commits=0;committed_rate=0;', 'commits=0;committed_rate=0; for(U j=0;j<24;j+=4){W(0x08bec298+j)=0;W(0x08c06390+j)=0;}')])
 for path in ('tools/goal252.py','tools/hold252.py'):
  replace(path,[("a.checkpoint.startswith('full252')","a.checkpoint=='full312'")])
 sys.path.insert(0,str(M))
 import ctxmap
 assert (0x3dc,0x350) in ctxmap.pairs(False,True)[0] and js(sy(f('safe')))['new_ctx']+0x3dc==0x08beb18c
 for name in ('p208_precision_handoff','handoff245','goal245','hold245'):
  path=V/('tests/'+name+'.c')
  t=path.read_text()
  assert t.count('H(0x09d24690)=')==1
  # Seed the actual BPM publisher as well as its shadow, as for a loaded track.
  path.write_text(t.replace('H(0x09d24690)=','H(0x08beb18c)=H(0x09d24690)='))
 # Exactly as in ARM 2.52, supply the relocated display manager table to UI mocks.
 for item in (V/'tests').rglob('*'):
  if item.suffix not in ('.S','.py','.c','.h'):continue
  t=item.read_bytes();u=re.sub(rb'0x0?e7367a8',hex(rec).encode(),t,flags=re.I)
  if u!=t:item.write_bytes(u)
 path=V/'tests/performance/run_touch12.py'
 t=path.read_text()
 assert 'C(jump_count,HAS_EARLY?12:8);' in t
 path.write_text(t.replace('C(jump_count,HAS_EARLY?12:8);','C(jump_count,12);'))
def task(key):
 r=subprocess.run([sys.executable,'-B',*tasks[key].split()],cwd=V,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=420)
 (V/(key+'.log')).write_bytes(r.stdout)
 print(key,r.returncode,'' if not r.returncode else r.stdout.decode(errors='replace')[-255:],flush=True)
 return r.returncode
if __name__=='__main__':
 keys=sys.argv[1:] or list(tasks)
 if not sys.argv[1:] or 'setup' in keys:prepare()
 keys=[k for k in keys if k!='setup']
 assert H((cp/'candidate_application.bin').read_bytes())==H(raw)
 path=V/'suite.json'
 d=js(path) if path.exists() else {'hardware':False,'raw':H(raw),'tests':{}}
 assert H(raw)==d['raw']
 with ThreadPoolExecutor(4) as pool:
  for key,code in zip(keys,pool.map(task,keys)):
   d['tests'][key]=code
   path.write_text(json.dumps(d,indent=2))
 assert not any(d['tests'].values()),d['tests']
