"""Verify the complete menu -> ARM -> Gate -> pads chain and the shared journal."""
from regress import *
def controls():
 m=js(sy(f('ahc4')))
 assert U(raw,m['tw_mode'])==0xba371d4 and U(raw,m['tw_region'])==0xc0e75bc and js(G)['VAR_GATE']==0x91d0ff0
 assert U(raw,m['tw_ej'])==0x91cafcc and U(raw,m['VAR_COHOOK'])==0x804f564
 fixture=V/'tests/performance/run_touch12.py'
 t=fixture.read_text()
 p1=t.index("static void cycle(void)")
 p2=t.index("int main(void){",p1)
 p3=t.index(' /* Contact remains',p2)
 p4=t.index(' say("TOUCH12 cases=',p3)
 setup=t[p2:p3]
 setup=setup.replace('int main(void){',r'''
#define REGION W(0x0c0e75bcu)
#define GATE W(0x091d0ff0u)
#define BANK W(0x091ca000u)
static U saved_gate,presses,slot;
static U gate_save(void){saved_gate++;return 0;}
static U clock_get(void){return 1200;}
static U node_lookup(U a,U b){(void)a;(void)b;return 0;}
static U stock_touch(U a,U x,U y,U d){(void)x;(void)y;(void)d;if(!a) REGION=0x1e;return 0;}
static U held(U key,U n){C(key,4);C(n,slot);return 1;}
static U eng(U n){C(n,slot);presses++;return n;}
static void down(U a,U x,U y){F(W(0x08d5278cu),U(*)(U,U,U,U))(a,x,y,0x0b6c7a28u);}
int main(void){''')
 body=r'''
 patch(0x08dd0128u,(U)stock_touch);patch(0x08d69b92u,(U)gate_save);
 patch(0x08cfbf5cu,(U)clock_get);patch(0x08db57b4u,(U)node_lookup);
 patch(0x0804f564u,(U)held); /* underlying model and engine tested separately */
 for(U trial=0;trial<2;trial++){
  fresh(); tick();
  patch(0x091cafccu,(U)eng);
  W(0x0ba371d4u)=7;REGION=0x1e;BANK=0;GATE=trial;saved_gate=0;
  down(1,33,213);C(REGION,0x29);C(GATE,1-trial);C(saved_gate,1);
  down(1,33,213);C(saved_gate,1);down(0,0,0);C(REGION,0x1e);
  for(U bank=0;bank<2;bank++){
   C(BANK,bank);
   for(U pad=0;pad<4;pad++){
    slot=bank*4+pad;presses=0;
    W(0x0b6c4264u)=0;down(1,156+pad*84,260);C(presses,0);C(REGION,0x30+pad);down(0,0,0);
    W(0x0b6c4264u)=1;down(1,156+pad*84,260);C(presses,1);C(REGION,0x30+pad);
    down(1,156+pad*84,260);C(presses,1);down(0,0,0);C(REGION,0x1e);
   }
   down(1,498,260);C(BANK,1-bank);down(1,498,260);C(BANK,1-bank);down(0,0,0);C(REGION,0x1e);
  }
  down(1,30,280);down(0,0,0);cycle();C(W(0x080f7f10u),23);
  presses=0;
  for(U pad=0;pad<6;pad++){
   down(1,136+(pad>>1)*172+(pad&1)*80,260);cycle();down(0,0,0);
   C(jump_count,pad+1);C(jumps[pad],pad+1);C(presses,0);C(BANK,0);
  }
  C(saved_gate,1);C(GATE,1-trial);
  down(1,30,250);down(0,0,0);cycle();C(W(0x080f7f10u),7);canaries();
 }
'''
 text=t[:p2]+setup+body+t[p4:]
 text=text.replace('timeout=180','timeout=22')
 # The old test stopped ahead of the other mods. Here we retain that entire
 # dispatch and model only the last, stock handler.
 text=text.replace("fixture=O/'touch.c';", """assert 'patch(0x0806133cu' in s
s=s[:s.index(' if(W(0x091bf4b8u)')]+s[s.index(' patch(0x08d23c16u'):]
fixture=O/'touch.c';""")
 text=text.replace('Actual sampler, collector trampoline and tail observer.','Full chain including menu, ARM, Gate, bank, selector and touch. Gate save, previous stock touch, loaded-slot lookup and engine endpoint modeled.')
 runner=fixture.with_name('run_joint.py')
 runner.write_text(text)
 path=V/'analysis'
 label='joint'+str(len(list(path.glob('joint*'))))
 r=subprocess.run([sys.executable,'-B',runner,'--checkpoint','full305','--label',label],cwd=V,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
 (V/'joint.log').write_bytes(r.stdout)
 print(r.stdout.decode(errors='replace')[-645:])
 assert r.returncode==0
def journal():
 sys.path.insert(0,str(TW))
 from sh4emu import CPU
 gate=js(G)['VAR_GATE']
 cl=js(sy(f('acolor')));color,auto=cl['ST'],cl['AUTOLD']
 c=CPU(bytearray(raw));count=0
 def steps(pc,args,stop):
  c.r[15]=0x0fff0000
  for i,v in enumerate(args):c.r[4+i]=v
  c.pc=pc;c.trace.clear()
  for i in range(120):
   if c.pc==stop:return
   c.step()
  raise AssertionError((hex(pc),hex(c.pc)))
 for idx in (0,1):
  buf=0xb707dd0+40*idx
  c.poke32(0xe7341ec,idx)
  for n in range(256):
   for mask in range(4):
    row=bytearray((n+(k-7)*17)%256 for k in range(40))
    for k,v in enumerate(row):c.wb(buf+k,v)
    c.poke32(gate,mask&1);c.poke32(color,mask>>1);c.poke32(auto,2)
    steps(0x8d69b92,(),0x8d69b9c)
    row[5]=(row[5]&127)|((mask&1)<<7)
    row[6]=(row[6]&127)|((mask>>1)<<7)
    assert bytes(c.rb(buf+k) for k in range(40))==row
    c.poke32(gate,7);c.poke32(color,7)
    steps(0x8d6a230,(buf,1),0x8d6a23c)
    assert (c.peek32(gate),c.peek32(color),c.peek32(auto))==(mask&1,mask>>1,0)
    count+=1
 r=dict(raw=H(raw),cases=count,both_buffers=True,all_legacy_byte7=True,boundary='stock pack/unpack continuations, no physical EEPROM',passed=True)
 (V/'journal.json').write_text(json.dumps(r,indent=2))
 print(r)
if __name__=='__main__':
 for key in sys.argv[1:] or ['journal','controls']:
  assert key in ['journal','controls']
  globals()[key]()
