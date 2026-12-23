"""Rerun the integrated 3.00 transport scenarios on the image recovered from the shipping package."""
from regress import *
rawsha=js(app.parent/'LAB.json')['app']
assert __debug__ and H(raw)==rawsha and raw==(P/'qa/armb/candidate_application.bin').read_bytes()
sd=js(sy(app))
old=(via/'qa/arma/candidate_application.bin').read_bytes()
assert sd['dsp_prog']=='700port8' and sd['dsp_base']==0x9300000 and len(raw)-0x1300000==0x6cc30
assert [U(raw,sd['labels'][k]) for k in ['L_dlo','L_dhi','L_dzn','L_dza']]==[0xa9300000,0xa936cc30,28,0x1183aa00]
assert raw[0x1300000:]==old[0x1300000:]==f('safe').read_bytes()[0x1300000:]
hs=js(sy(f('ahc4')))
assert U(raw,hs['VAR_COHOOK'])==sd['labels']['co_hook']
assert (via/'prototype/s14_markers.bin').read_bytes()==f('amarkers').read_bytes()
assert js(via/'prototype/s14_markers.bin.syms.json')==js(sy(f('amarkers')))
for lo,hi in [(0x8dc4140,0x8dc4400),(0x8dc2e60,0x8dc3100)]:
 assert raw[lo-B:hi-B]==N.read_bytes()[lo-B:hi-B]
tests=[
 (D/'brick_guard.py',(app,S,K,f('p8'),O),'RESULT: 26/26'),
 (M/'arm_pre8.py',(app,),'RESULT: 355/355'),
 (M/'verify_list8.py',(f('button'),app),'RESULT: 13/13'),
 (M/'verify_carry.py',(app,sy(f('ahc4'))),'RESULT: 263/263'),
 (HC/'verify_padstate.py',(app,sy(f('ahc4'))),"1694/1694 checks passed (18 slot-cache checks skipped: retired on this app by the DSP mod's stage 20, audit T5-16c)"),
 (HC/'verify_delete.py',(app,sy(f('ahc4'))),"530/530 checks passed (84 stock-DSP cases skipped: retired on this app by the DSP mod's stage 20, audit T5-16c)"),
 (HC/'verify_unpack.py',(app,sy(f('ahc4')),K,'--hc4-overview=0'),'RESULT: UNPACK OK  (602640 B as 45398 B + a 10080 B buffer)'),
 (TW/'verify_arm_markers.py',(app,S,K),'252/252 checks passed')]
report=dict(raw=rawsha,dsp_length=len(raw)-0x1300000,dsp=H(raw[0x1300000:]),matches_300=True,hardware=False,results={})
for t,args,end in tests:
 if len(sys.argv)>1 and t.stem not in sys.argv[1:]:continue
 try:
  env={**mkenv,"MK2CORE_HC4_SYMS":sy(f('ahc4'))}
  if t.stem=='verify_arm_markers':env.update(TW_HC8_SYMS=sy(f('ahc4')),ARM_M_SYMS=sy(f('amarkers')),ARM_252=N,ARM_ISOLATE_COHK=hs['VAR_COHOOK'])
  run(t,*args,log='live_'+t.stem,**env)
  log=(out/('live_'+t.stem+'.log')).read_bytes()
  assert end in log.decode('utf-8').splitlines(), (t.stem,log[-100:])
  report['results'][t.stem]=dict(passed=True,source=H(t.read_bytes()),log=H(log),result=end)
 except Exception as e:
  print('ERROR',t.name,str(e)[:128],flush=True)
  report['results'][t.stem]=dict(passed=False,source=H(t.read_bytes()))
 report['passed']=len(report['results'])==len(tests) and all(t['passed'] for t in report['results'].values())
 (P/('transport_live.json' if len(sys.argv)==1 else 'transport_partial.json')).write_text(json.dumps(report,indent=2))
assert all(t['passed'] for t in report['results'].values())
