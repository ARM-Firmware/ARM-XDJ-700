"""ARM 3 lab. Reproduce 700EVO transport, no Key Shift, FLAC or package. GPL-3.0."""
import os,sys,hashlib,subprocess,shutil,json,struct
from pathlib import Path
P=Path(__file__).resolve().parent
R=P/'ref'
E=R/'evo'
out=P/'prototype'
root=out/'local'
X=root/'Firmware Mods/XDJ-700'
TW=X/'XDJ700 Tweaks/src'
HC=X/'XDJ700 8 hot cues (stock DSP)/src'
D=X/'XDJ700 DSP mod - 8 hot cues + flac + key shift/src'
M=D/'mk2core'
O=Path.home()/'Downloads/XDJ700_v115 (1)/XDJ700.UPD'
S=R/'stock.bin'
K=R/'mk2.bin'
G=P/'qa/performance/gate.syms.json'
B=0x8000000
def H(v):return hashlib.sha256(v).hexdigest()
def js(p):return json.loads(Path(p).read_bytes())
def sy(p):return str(p)+'.syms.json'
def run(script,*args,log=None,**env):
 env={k:str(v) for k,v in env.items()}
 env.update(C6XDIS=str(P/'deps/c6xdis_raw.exe'),PYTHONPATH=str(P/'deps'),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
 print('>',script.name,flush=True)
 r=subprocess.run([sys.executable,'-B',script,*args],cwd=script.parent,env={**os.environ,**env},stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (out/((log or script.stem)+'.log')).write_bytes(r.stdout)
 if r.returncode:
  print(r.stdout[-1650:].decode(errors='replace'));r.check_returncode()
 print(r.stdout[-180:].decode(errors='replace').strip(),flush=True)
def init():
 assert __debug__ and H(O.read_bytes())=='73edec9802da51672257c2599efc04209dc92478fcbaa1a0425b3b122e33f99c'
 if (E/'.git').exists():
  assert subprocess.check_output(['git','-C',str(E),'rev-parse','HEAD'],text=True).strip()=='6d5d17e214609884ed1092d2e0de2e62e21cb2ee'
  assert not subprocess.check_output(['git','-C',str(E),'status','--porcelain'])
 expected=js(R/'EVO_FILES.json')
 assert H(json.dumps(expected,sort_keys=True).encode())=='641731bf2459f80f5640ae9a3047124a7c8be632812924f31d89a51b2f032da1'
 for n,h in expected.items():assert H((E/n).read_bytes())==h,n
 for name in ['tools','Firmware Mods/XDJ-700']:
  assert all(t.relative_to(E).as_posix() in expected for t in (E/name).rglob('*') if t.is_file())
 for src,key,dirn in [(S,'stock','XDJ700'),(K,'mk2','XDJ1KMK2')]:
  assert H(src.read_bytes())==js(R/'input.json')[key]['raw']
  target=root/'firmware/extracted'/(dirn+'_fw_extracted')/'MAIN_app_0xA8000000.bin'
  target.parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(src,target)
 for f in ('Firmware Mods/XDJ-700','tools'):
  if not (root/f).exists():shutil.copytree(E/f,root/f)
 # The standalone ARM project doesn't include fractional quantize. Insert after HOT CUE COLOR.
 for file,old,new in [(TW/'build_gate.py','ABOVE, GATE_TEXT = "QUANTIZE BEAT VALUE"','ABOVE, GATE_TEXT = "HOT CUE COLOR"'),
                       (HC/'build_hc4.py','APPEND = 0x091bd800','APPEND = 0x09289000')]:
  text=(E/file.relative_to(root)).read_text(encoding='utf-8')
  assert text.count(old)==1
  file.write_text(text.replace(old,new),encoding='utf-8')
 # The former ui_blink literal points at its relocated backing store. Verify the
 # original and translated absolute address before accepting that exact word.
 original=(E/(M/'own8.py').relative_to(root)).read_text(encoding='utf-8')
 key='439a64677a39454f'
 relocated=0x09297a00
 assert original.count(key)==1 and H(struct.pack('<I',relocated-(0x9289000-0x91bd800)))[:16]==key
 (M/'own8.py').write_text(original.replace(key,H(struct.pack('<I',relocated))[:16]),encoding='utf-8')
def f(t):return out/(t+'.bin')
hcenv=dict(TW_COLOURS_FROM_LIST=1,HOTCUE_CLONE_BASE='0x093c0000',HOTCUE_CLONE_END='0x09400000')
mkenv=dict(MK2CORE_DSP='0x09300000',MK2CORE_GRID_POOL='1',MK2CORE_FWDWALK='0',MK2CORE_BACKWALK='0',MK2CORE_HC4_SYMS=sy(f('hc4')),MK2CORE_BJR_SYMS=G)
def gui():
 assert js(G)==dict(GATE=1,VAR_GATE=0x91d0ff0,GATE_ENG=0x91d0ff4,G_STATE=0x91d0ff8,G_SLOT=0x91d0ffc)
 run(TW/'build_hotcue.py',S,f('color'),**hcenv)
 run(HC/'build_hc4.py',f('color'),K,f('hc4'),HC4_OVERVIEW=0)
 run(TW/'build_markers.py',f('hc4'),f('markers'),K,TW_HC8_SYMS=sy(f('hc4')))
 assert all(not struct.unpack_from('<I',f('markers').read_bytes(),v-B)[0] for k,v in js(G).items() if k!='GATE')
 run(TW/'build_gate.py',f('markers'),f('gate'),'--engine','none','--bjr',G)
def port():
 run(D/'dsp_patch.py',f('hc4'),f('p8'),out/'p8.txt',PORT8_PARTS='tables,sites,hard,banks')
def core():
 run(M/'transplant.py',f('gate'),f('core'),**mkenv)
def route():
 run(M/'routeb.py',f('core'),f('p8'),f('rb'),**mkenv)
 run(D/'failsafe.py',O,f('rb'),f('safe'))
def verify():
 run(M/'verify_transplant.py',f('gate'),f('core'),**mkenv)
 run(M/'verify_own8.py',f('gate'),f('core'),**mkenv)
 run(M/'verify_routeb.py',f('core'),f('p8'),f('rb'),**mkenv)
 run(D/'verify_failsafe.py',O,f('rb'),f('safe'))
if __name__=='__main__':
 for action in sys.argv[1:] or ['init','gui','port','core','route','verify']:
  assert action in ('init','gui','port','core','route','verify')
  globals()[action]()
