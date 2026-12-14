"""Recompose ARM 2.52 with two Phase Meter choices. No packer/device I/O. GPL-3.0."""
from evo_stage import *
A=P.parent/'phase252'
sys.path.insert(0,str(A/'tools'))
from toolchain import resolve_toolchain
tc=resolve_toolchain()
C=A/'checkpoints'
release=P.parents[1]/'outputs/ARM_XDJ700_MAIN_2.52_TEST'
SC=A/'menu_src/Firmware Mods/XDJ-700/XDJ700 Shortcut Screen + Matching/src'
FT=SC.parents[1]/'XDJ700 Filter/src'
orig=C/'full252_c'
N=orig/'candidate_application.bin'
SHA='858604e9dae5f6a32db8e9c4d02232066c28f9e67d9ec95c870c3e7965dbc3db'
BASE='cede8089bebaa509fbfc734a1f938931f43ab092f7cce4996bff74e29d2fdd06'
def U(data,addr):return struct.unpack_from('<I',data,addr-B)[0]
def W(data,addr,val,old=None):
 if old!=None:assert U(data,addr)==old,(hex(addr),hex(U(data,addr)),hex(old))
 struct.pack_into('<I',data,addr-B,val)
def protect():
 assert __debug__ and H(N.read_bytes())==SHA and N.read_bytes()==(C/'full252_d/candidate_application.bin').read_bytes()
 assert H((release/'XDJ700.UPD').read_bytes())=='b96c7380156c394d05dc44da6d448cb712e0a3626f95be4640e847ad616e04c8'
 z=release.name+'.zip'
 assert H((R/z).read_bytes())==H((release.parent/z).read_bytes())=='7c6c31db9e5561d749b10d78e0e3393cf60aae12f8a3dab7532f55137a038e8f'
 backup=R/'protected.json'
 if not backup.exists():
  files=[N,release/'XDJ700.UPD',release.parent/z,R/z,*release.parent.glob('XDJ700_RECOVERY*/**/*.UPD'),O,Path.home()/'Downloads/XDJ1000MK2_v145/XDJ1KMK2.UPD']
  files.extend(k for k in release.iterdir() if k.is_file())
  files.extend((C/n/'candidate_application.bin') for n in ('sol204_a','clean234_a','master252_c','axis252_c','full252_d'))
  backup.write_text(json.dumps({str(k):H(k.read_bytes()) for k in files},indent=2))
 for k,v in js(backup).items():assert H(Path(k).read_bytes())==v,k
def clean():
 protect()
 raw=N.read_bytes()
 clean=(C/'clean234_a/candidate_application.bin').read_bytes()
 m=js(orig/'MANIFEST.json')
 assert H(clean)==BASE and m['candidate_sha256']==SHA and len(m['type3_hooks'])==30
 # Verify that reversing exactly the 30 stacked writes returns 2.04 before the independent dual-mode fixes.
 v=bytearray((C/'master252_c/candidate_application.bin').read_bytes()[:0x11c5014])
 for h in m['type3_hooks']:
  i=int(h['address'],16)-B
  before,after=bytes.fromhex(h['before']),bytes.fromhex(h['after'])
  assert v[i:i+len(after)]==after and len(before)==len(after)
  v[i:i+len(after)]=before
 assert v==(C/'sol204_a/candidate_application.bin').read_bytes() and H(v)=='5382755cd4398fb6b2a39029f943f97fc9f1369d69140f65733b3865f69d6c07'
 # 2.34 only added the two pitch entry points and two decoders for old journal values.
 for site in [0x8d4c18c,0x8d4a1b0,0x8d4a6dc,0x91bd928,0x91be0c8]:
  assert 0x91c5020<=U(clean,site)<B+len(clean)
  W(v,site,U(clean,site))
 v[0x11c471c:0x11c4738]=clean[0x11c471c:0x11c4738]
 assert clean==v+bytes(12)+(C/'clean234_a/precision.bin').read_bytes()
 # Verify every input byte in the 2.52 common image, including all reverted menu changes and hooks.
 x=bytearray(raw[:0x11c5014])
 for l,h,b,a in js(A/'analysis/final242/ARM_MENU.json')['sites']:
  i,k=int(l,16)-B,int(h,16)-B
  if i==0x11c472c:continue
  assert x[i:k]==bytes.fromhex(a),(l,h)
  x[i:k]=bytes.fromhex(b)
 assert x[0x11c471c:0x11c4738]=='MAIN 2.52 TEST'.encode('utf-16le')
 x[0x11c471c:0x11c4738]='MAIN 2.44 TEST'.encode('utf-16le')
 for a in [0x8d364d0,0x91c3be4,0x8d4a1b0,0x8d4a6dc]:W(x,a,U((C/'master252_c/candidate_application.bin').read_bytes(),a))
 assert x==(C/'master252_c/candidate_application.bin').read_bytes()[:len(x)]
 return bytearray(clean+b'\xff'*(0x11cc000-len(clean)))
def do(args,folder):
 r=subprocess.run(args,env={**os.environ,'TW_PM_STACKED':'0'},capture_output=True,timeout=140)
 (folder/(Path(args[2]).stem+'.log')).write_bytes(r.stdout+r.stderr)
 if r.returncode:print((r.stdout+r.stderr)[-1350:].decode(errors='replace'));r.check_returncode()
def panels(raw,folder,table=0x91c4804,extra=False):
 folder.mkdir(exist_ok=True,parents=True)
 mk=bytearray(K.read_bytes())
 for k in range(0x585,0x58b):
  offset=0x120000+U(mk,B+0x120000+44*k+32)
  for y in range(13,22):
   for x in range(10,59):struct.pack_into('<H',mk,offset+(72*y+x)*2,[0xffff,0xfe40,0x04bf][(y-13)//3])
 sw=folder/'swatch.bin';sw.write_bytes(mk)
 src=folder/'input.bin';src.write_bytes(raw)
 short=folder/'shortcut.bin';core=folder/'filter.bin';full=folder/'full.bin'
 assert len(raw)==0x11cc000
 # Keep ARM's bridge, Fine and Gate words in a dedicated fifth page even with two phase tiles.
 sc=P/'base/menu/Firmware Mods/XDJ-700'/SC.parent.name/'src'
 if not sc.exists():shutil.copytree(SC.parents[1],sc.parents[1])
 script=(SC/'build_shortcut.py').read_text(encoding='utf-8')
 pat='AREA_END = AREA + (0x5000 if PM_ST else 0x4000)'
 assert script.count(pat)==1
 (sc/'build_shortcut.py').write_text(script.replace(pat,'AREA_END = AREA + 0x5000'),encoding='utf-8')
 do([sys.executable,'-B',sc/'build_shortcut.py',src,short,K,sw],folder)
 t=js(sy(short))
 assert t['PM_STACKED']==0 and len(t['QUICK'])==9 and t['AREA']==0x091cc000 and t['cur']<0x091d0000
 do([sys.executable,'-B',FT/'build_filter.py',short,core,K],folder)
 do([sys.executable,'-B',FT/'build_screen.py',core,full,K,sy(core)],folder)
 image=bytearray(full.read_bytes())
 assert len(image)<0x1289000 and image[0x11bd7a0:0x11cc000]==raw[0x11bd7a0:]
 # Bind two choices and keep all seven other ARM actions in the same visual positions.
 orig_c=(A/'experiments/menu241/quick.c').read_text()
 text=(orig_c.replace('0,0,0,3,3,3','0,0,3,3,3').replace('0,1,2,0,1,2','0,1,0,1,2').replace('extern U p209_selected(void);','').replace('p209_selected()?2u:','').replace('<10?','<9?').replace('<10u','<9u').replace('0x091c4804',hex(table)))
 assert 'p209' not in text and '0,0,3,3,3,20,20,21,21' in text
 (folder/'quick.c').write_text(text)
 start=0x091d00c0
 ld=folder/'menu.ld'
 ld.write_text('OUTPUT_FORMAT("elf32-shl")\nOUTPUT_ARCH(sh)\nENTRY(arm_read)\nSECTIONS { . = '+hex(start)+'; .bridge : { *(.text*) *(.rodata*) } /DISCARD/ : { *(.data*) *(.bss*) *(.comment) *(.note*) *(.eh_frame*) } }\n')
 elf=folder/'bridge.elf'
 subprocess.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-ffreestanding','-fno-leading-underscore','-Wall','-Werror','-Os','-nostdlib','-fno-builtin','-Wl,-T,'+str(ld),'-o',elf,folder/'quick.c',A/'experiments/menu241/quick.S'],check=True)
 subprocess.run([tc/'sh-elf-objcopy.exe','-j','.bridge','-O','binary',elf,folder/'bridge.bin'],check=True)
 nm=subprocess.check_output([tc/'sh-elf-nm.exe','-n',elf],text=True)
 names={v[2]:int(v[0],16) for line in nm.splitlines() if len(v:=line.split())==3}
 blob=(folder/'bridge.bin').read_bytes()
 assert start+len(blob)<=0x91d0280 and image[start-B:start-B+len(blob)]==bytes([255])*len(blob),('bridge',len(blob),image[start-B:start-B+10].hex())
 image[start-B:start-B+len(blob)]=blob
 for entry,fn in [('q_read','arm_read'),('q_set','arm_pick'),('wf_current','arm_wave'),('sc_wfset','arm_color')]:
  pc=t[entry];lit=(pc+8)&~3
  assert lit>=pc+6 and start<=names[fn]<start+len(blob)
  data=struct.pack('<HHH',0xd200+((lit-((pc+4)&~3))//4),0x422b,0x6403 if entry=='q_set' else 9)
  data+=b'\x09\0'*((lit-pc-6)//2)+struct.pack('<I',names[fn])
  pos=pc-B
  assert image[pos:pos+len(data)]==short.read_bytes()[pos:pos+len(data)]
  image[pos:pos+len(data)]=data
 for i,val in enumerate([0,1,0,1,2,0,1,0,1]):struct.pack_into('<IBBBB',image,t['OPTS']-B+i*8,i,val,4,0,0)
 for i,tile in enumerate(t['tiles']):
  if tile[-1]==4:
   assert tile[4]==t['PH_G']
   struct.pack_into('<4H',image,t['TILES']-B+12*i,0,0,0,0)
   image[t['TILES']-B+12*i+11]=0
 moved=js(sy(full))['REC7']
 assert U(image,0x08dd2db8)==moved
 prior=0xe7367a8-0xe709f28+0xe36fcc
 assert image[moved-B:moved-B+576]==raw[prior:prior+576]
 loads=[0x8083918,0x80f9384,0x91bf26c,0x91bf444,0x91c4540]
 assert image.count(struct.pack('<I',0xe7367a8))==len(loads)
 for slot in loads: W(image,slot,moved,0xe7367a8)
 return image
def fine(image,folder):
 old=N.read_bytes()
 code=(orig/'fine.bin').read_bytes()
 prior=U((C/'axis252_c/candidate_application.bin').read_bytes(),0x08d4a1b0)
 assert code.count(struct.pack('<I',prior))==1 and old[0x11d0280:0x11d0280+len(code)]==code
 code=code.replace(struct.pack('<I',prior),struct.pack('<I',0x091c50ec))
 assert image[0x11d0280:0x11d0280+len(code)]==b'\xff'*len(code)
 image[0x11d0280:0x11d0280+len(code)]=code
 for addr,prev in [(0x8d4a1b0,0x91c50ec),(0x8d4a6dc,0x91c50ec),(0x8d364d0,0x8cf36e6),(0x91c3be4,0x91c39ec)]:
  W(image,addr,U(old,addr),prev)
 image[0x11c471c:0x11c4738]='MAIN 3.00 TEST'.encode('utf-16le')
 return image
if __name__=='__main__':
 path=P/'base'/('build'+sys.argv[1])
 result=fine(panels(clean(),path),path)
 (path/'no_stack.bin').write_bytes(result)
 print('no stack',H(result),hex(len(result)+B))
