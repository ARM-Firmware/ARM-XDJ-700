"""Acceptance on the actual ARM image. Adapt the upstream addresses and chain order."""
from regress import *
def gate():
 m=js(sy(f('button')))
 assert m['UI_SLOT']==0x8e63804
 for k,v in ((0x8b29710,0x923219c),(0x8d5278c,0x9230bb4),(0x91cf818,0x8061330),(0x8dd2dc0,0x922fa84),(0x91ca3d4,0x8dd0128)):
  assert U(raw,k)==v
 # The filter and shortcut call the previous UI hooks. Check the call chain
 # and use the exact slot used by the ARM display dispatcher.
 for name,addr in [('ACC_LIT',0x91cdf50),('TOUCH_LIT',0x80614d0),('UI_SLOT',0x922fa8c)]:
  assert U(raw,m[name])!=0
  match=[h for h in m['HOOKS'] if h[0]==m[name]]
  assert len(match)==1
  match[0][0]=m[name]=addr
 gf=app.parent/'gate_final.json'
 gf.write_text(json.dumps(m))
 translate(TW/'verify_gate.py',TW/'verify_arm_gate.py',[
 ("not (SY.get('BUTTON') and not SY['OWN_WORDS'])",'SY["BUTTON"] and not SY["OWN_WORDS"] and u32(IMG,GATE_ENG)==1'),
 ("the GATE button only without --bjr (in the Combined build stage 3b draws it, once)","ARM GATE button and own8 share one set of words"),
 ("QUANTIZE BEAT VALUE","HOT CUE COLOR"),
 ("SY['TOUCH_PREV'] == bm.TOUCH_FN and SY['UI_PREV'] == bm.REFRESH_FN and SY['UI_SLOT'] == bm.perform_refresh_slot(IMG)","SY['TOUCH_PREV'] == 0x091ca160 and SY['UI_PREV'] == 0x091ca928 and SY['UI_SLOT'] == u32(IMG,0x8dd2dc0)+8"),
 ('stock PERFORM touch','hc4 PERFORM touch'),('stock refresh','hc4 refresh')])
 run(TW/'verify_arm_gate.py',app,gf,'--in',f('button'),'--final','--stock',S,'--mk2',K)
def markers():
 # Upstream isolated non-carry tests explicitly assume a null COHOOK. The integrated
 # carry-over decision, with the live hook and pending loads, runs in verify_carry.
 # Assert the two full column bodies against ARM 2.52, including its custom renderer.
 hs=js(sy(f('ahc4')))
 assert U(raw,hs['VAR_COHOOK'])==js(sy(app))['labels']['co_hook']
 shutil.copyfile(sy(f('ahc4')),app.parent/'s02_hc4.bin.syms.json')
 for lo,hi in [(0x8dc4140,0x8dc4400),(0x8dc2e60,0x8dc3100)]:
  assert raw[lo-B:hi-B]==N.read_bytes()[lo-B:hi-B]
 translate(TW/'verify_markers.py',TW/'verify_arm_markers.py',[
 ("IMG = open(APP, 'rb').read()", """IMG = bytearray(open(APP,'rb').read())
struct.pack_into('<I',IMG,int(os.environ['ARM_ISOLATE_COHK'])-0x8000000,0)
IMG=bytes(IMG)
ARM252=open(os.environ['ARM_252'],'rb').read()
print('Unit test with COHOOK disabled only here. Run verify_carry independently.')"""),
 ('IMG[lo - B:hi - B] == SIMG[lo - B:hi - B]',"IMG[lo - B:hi - B] == (ARM252 if lo in (DETAIL+10, PCOL+10) else SIMG)[lo - B:hi - B]"),
 ('0x080f60','0x091c60'),('0x080fa000','0x091ca000'),("open(APP + '.syms.json')","open(os.environ['ARM_M_SYMS'])")])
 run(TW/'verify_arm_markers.py',app,S,K,TW_HC8_SYMS=sy(f('ahc4')),ARM_M_SYMS=sy(f('amarkers')),ARM_252=N,ARM_ISOLATE_COHK=hs['VAR_COHOOK'])
def extra():
 assert js(sy(app))['own8']['ram']==js(sy(f('safe')))['own8']['ram']
 shutil.copyfile(sy(f('amarkers')),out/'s14_markers.bin.syms.json')
 shutil.copyfile(f('amarkers'),out/'s14_markers.bin')
 for task,args in [(HC/'verify_padstate.py',(app,sy(f('ahc4')))),(M/'verify_list8.py',(f('button'),app)),(M/'verify_carry.py',(app,sy(f('ahc4')))),(M/'verify_pre8.py',(app,)),(HC/'verify_delete.py',(app,sy(f('ahc4')))),(HC/'verify_unpack.py',(app,sy(f('ahc4')),K,'--hc4-overview=0'))]:
  if len(sys.argv)>2 and task.stem not in sys.argv[2:]:continue
  if task.stem=='verify_pre8':
   sd=js(sy(app))
   assert sd['dsp_prog']=='700port8' and sd['dsp_base']==0x9300000 and len(raw)-0x1300000==0x6cc30
   assert [U(raw,sd['labels'][k]) for k in ['L_dlo','L_dhi','L_dzn','L_dza']]==[0xa9300000,0xa936cc30,28,0x1183aa00]
   translate(task,M/'arm_pre8.py',[("lo, n = S['dsp_base'], 0x87af0","lo, n = S['dsp_base'], 0x6cc30")])
   task=M/'arm_pre8.py'
  run(task,*args,log='arm_'+task.stem,**{**mkenv,"MK2CORE_HC4_SYMS":sy(f('ahc4'))})
if __name__=='__main__':
 for k in sys.argv[1:2]:
  assert k in ['gate','markers','extra']
  globals()[k]()
