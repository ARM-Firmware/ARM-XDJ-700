"""Recheck port8 machine code, shims and Gate scenarios on ARM, not just EVO."""
from regress import *
def bind_meta():
 meta=js(sy(f('safe')))
 meta['retired']['hc4']=[[mapped(v) for v in r] for r in meta['retired']['hc4']]
 meta['hc4_syms']=sy(f('ahc4'))
 def absolute(x):
  if type(x)==list:return [absolute(v) for v in x]
  if type(x)==dict:return {k:absolute(v) for k,v in x.items()}
  return mapped(x) if type(x)==int else x
 meta['hc4']=absolute(meta['hc4'])
 meta['own8']=absolute(meta['own8'])
 hs=js(meta['hc4_syms'])
 for name in ['cohook','foreign','modelkey','mask','rebuilt','loaded','loopmask','delmode']:
  assert meta['hc4'][name]==hs['VAR_'+name.upper()]
 assert U(raw,hs['VAR_COHOOK'])==meta['labels']['co_hook']
 for pair in meta['retired']['folds']:
  gate,n=pair
  assert mapped(gate)!=gate and raw[mapped(gate)-B:mapped(gate)-B+n]==f('safe').read_bytes()[gate-B:gate-B+n]
  pair[0]=mapped(gate)
 Path(sy(app)).write_text(json.dumps(meta))
def verify8():
 assert app.read_bytes()==(P/'qa/armb/candidate_application.bin').read_bytes()
 check()
 sys.path.insert(0,str(M))
 import own8
 src=f('button').read_bytes()
 orig=f('gate').read_bytes()
 bind_meta()
 def shift(t):
  return re.sub(r'0x080f([6789ab][a-f0-9]{3})\b',r'0x091c\1',t)
 adapter=shift((M/'own8.py').read_text(encoding='utf-8'))
 updates={}
 for lo,hi,n,e,h,d in own8.HC4_DEAD:
  assert h==H(orig[lo-B:hi-B])[:16]
  translated=H(src[mapped(lo)-B:mapped(hi)-B])[:16]
  if h!=translated:
   assert updates.setdefault(h,translated)==translated
 for h,val in updates.items():
  assert sum(r[4]==h for r in own8.HC4_DEAD)==adapter.count(h)
  adapter=adapter.replace(h,val)
 (M/'arm_own8.py').write_text(adapter,encoding='utf-8')
 test=shift((M/'verify_own8.py').read_text(encoding='utf-8')).replace('import own8\n','import arm_own8 as own8\n')
 (M/'arm_check8.py').write_text(test,encoding='utf-8')
 run(M/'arm_check8.py',f('button'),app,**{**mkenv,"MK2CORE_HC4_SYMS":sy(f('ahc4'))})
if __name__=='__main__':verify8()
