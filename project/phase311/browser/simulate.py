"""Replay USB + LINK browser source changes on the exact MAIN 3.11 application, offline."""
from pathlib import Path
import subprocess as sp,os,sys,hashlib,re,json
base=Path(__file__).resolve().parent
os.chdir(base)
lab=base.parents[1]/'phase311'
tests=lab.parent/'phase252/tests'
tc=Path(os.environ['SH_ELF_BIN'])
env={**os.environ,'TEMP':str(base),'TMP':str(base),'TMPDIR':str(base)}
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
raw=lab/'qa/arma/candidate_application.bin'
assert sha(raw)=='cbc72831bc9e70b04723e7bbcc82744e40b2280c929d5b375de23d605e482b93'
assert sha(lab/'link303.c')=='5c902c0aa8baeac2b6b68eda396645815fc4133e77cd4bae0e8db2536aa46c8e'
assert sha(lab/'route303.c')=='069e689f0949e32b2caee2ef0243ba6e7033dd3a969da5c061dc66f0d21f90ce'
n=int(sys.argv[1]) if len(sys.argv)>1 else 2048
name='combo'+str(n)
assert 1<=n<=8192
source=(lab/'link303.c').read_text().replace('int main(void){\n init();','int original_link(void){\n init();')
assert 'original_link' in source
source+='#define ROUNDS '+str(n)+'u\n'+(base/'cycles.c').read_text()
c=base/(name+'.c')
c.write_text(source)
elf=base/(name+'.elf')
r=sp.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-I',lab,'-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(tests/'core_sim.ld'),'-o',elf,tests/'core_start.S',c,'-lgcc'],capture_output=True,env=env)
(base/(name+'.compile')).write_bytes(r.stdout+r.stderr)
assert r.returncode==0,r.stderr[:1600]
gdb=base/(name+'.gdb')
gdb.write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+raw.as_posix()+' binary 0x08000000','delete breakpoints','continue','if $_isvoid($_exitcode)','info registers','x/8i $pc','end'])+'\n')
r=sp.run([tc/'sh-elf-gdb.exe','-batch','-x',gdb,elf],capture_output=True,env=env,timeout=540)
log=(r.stdout+r.stderr).decode(errors='replace')
(base/(name+'.log')).write_text(log)
print(log[-1400:])
stats={k:int(v,16) for k,v in re.findall(r'(\w+)=0x([0-9a-f]{8})',log)}
assert 'exited normally' in log and r.returncode==0 and 'warning 0x' not in log and 'failed ' not in log
assert stats['alloc']==stats['freed'] and stats['queries']==stats['closed']
assert stats['failures']==0 and stats['usb']==stats['link']==n
assert stats['requests']==n and stats['replies']==stats['rows']+2*n
assert stats['changes']==n*2-1 and stats['clears']==n*2
assert stats['fallback']>0 and stats['owned']>0
result={'raw':sha(raw),'hardware':False,'fixture':{f.name:sha(f) for f in [Path(__file__),base/'cycles.c',lab/'link303.c',lab/'route303.c',tests/'core_start.S',tests/'core_sim.ld',c,base/(name+'.log')]},'stats':stats,'passed':True}
(base/(name+'.json')).write_text(json.dumps(result,indent=2))
print(stats)
