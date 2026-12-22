"""Run the original 3.00 integration tests with the 3.10 binary as the DUT."""
from regress import *
def hotcue():
 src=via/'qa/arma'
 old=(src/'candidate_application.bin').read_bytes()
 for a in range(0x91c6000,0x923219c,4):
  if a==0x922fb84:continue
  assert U(old,a)==U(raw,a)
 assert raw[0x1290000:0x12a1000]==old[0x1290000:0x12a1000]
 assert (app.parent/'candidate_application.bin.syms.json').read_bytes()==(src/'candidate_application.bin.syms.json').read_bytes()
 run(TW/'verify_arm_gate.py',app,app.parent/'gate_final.json','--in',f('button'),'--final','--stock',S,'--mk2',K)
 run(M/'arm_check8.py',f('button'),app,**{**mkenv,"MK2CORE_HC4_SYMS":sy(f('ahc4'))})
if __name__=='__main__':
 import joint,panels_test,options
 checks={'hotcue':hotcue,'panels':panels_test.verify_panels,'controls':joint.controls,'journal':joint.journal,'utility':options.check_options}
 r=out/'extra.json'
 d=js(r) if r.exists() else {'raw':H(raw),'tests':{}}
 assert d['raw']==H(raw)
 for n in sys.argv[1:] or list(checks):
  print(n,flush=True)
  checks[n]()
  d['tests'][n]='passed'
  r.write_text(json.dumps(d,indent=2))
