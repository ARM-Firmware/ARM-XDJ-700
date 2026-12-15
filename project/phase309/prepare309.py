"""Reuse the ARM target fixtures from a sibling checkout with a new writable output."""
from pathlib import Path
import shutil
P=Path(__file__).resolve().parent
A=P.parent/'phase300'
def adapt(src,subs):
    t=(A/src).read_text(encoding='utf-8')
    for s,r in subs:
        assert s in t,s
        t=t.replace(s,r)
    (P/src).write_text(t,encoding='utf-8')
prelude="""import sys,os,subprocess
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
"""
adapt('regress.py',[('from compose import *',prelude),('3.00','3.09'),('full300','full309')])
for name in ['joint.py','options.py','panels_test.py','main_only.py','container_lab.py']:
    t=(A/name).read_text(encoding='utf-8').replace('3.00','3.09').replace('full300','full309').replace('package300','package309').replace("verify.with_name('arm_verify_upd.py')","P/'arm_verify_upd.py'")
    (P/name).write_text(t,encoding='utf-8')
for name in ('shortcut.bin.syms.json','filter.bin.syms.json','candidate_application.bin.syms.json','gate_final.json','s02_hc4.bin.syms.json'):
    shutil.copyfile(A/'qa/arma'/name,P/'qa/arma'/name)

path=P/'regress.py'
t=path.read_text(encoding='utf-8')
assert t.count("'0x080f9384,'")==1
t=t.replace("'0x080f9384,'","'0x080f9384,0x080f9e70,0x080f9e74,0x080f9e78,0x080f9e7c,'")
t=t.replace('def prepare():','''def prepare():
 assert raw[0xf9e70:0xf9e80].hex()=='a45383673837723ef08dec33ed8b04c8'
 assert raw[0xf9e5a:0xf9e60].hex()=='341d4faf0900'
''')
path.write_text(t,encoding='utf-8')
