"""Exercise 72-byte page request allocation denial at the callers of both native browser paths."""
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
n=int(sys.argv[1]) if len(sys.argv)>1 else 120
name='recover'+str(n)
assert 1<=n<=8192
source=(lab/'link303.c').read_text().replace('int main(void){\n init();','int original_link(void){\n init();')
assert 'original_link' in source
source=source.replace('static U space(U n){','''static U refuse,refused,attempt,returns[2],warnings;
static U space(U n){
 if(refuse && n==72 && !owner_page){refuse=0;refused++;return 0;}''')
source=source.replace(' F(0x08ba4804,void(*)(U))(req_packet);req_packet=0;', ''' if(attempt){
  T(refuse,0);T(req_packet,0);T(qw,0);T(qr,0);T(livebuf,0);T(live,0);T(lookups,closed);
  if(attempt<=6){say("denial side=");hex(side);say(" returned=");hex(returned);say(" count=");hex(W(t));say(" secondary=");hex(W(CTX+0xe6dc));say("\\n");}
  if(!returns[side?1:0])returns[side?1:0]=returned;
  T(returned,returns[side?1:0]);T(returned,0);T(W(t),0);T(W(CTX+0xe6dc),0);T(warnings,0);
  return;
 }
 F(0x08ba4804,void(*)(U))(req_packet);req_packet=0;''')
source=source.replace('static U warn2(U tag,U arg,U info){','static U warn2(U tag,U arg,U info){ if(attempt){warnings++;return 0;}')
source+='#define ROUNDS '+str(n)+'u\n'+"""
int main(void){
 init();device=1;owner=2;
 for(U i=0;i<ROUNDS;i++){
   U len=1+(i%7),start=i%2?16-len:0;
   U side=i%6;
   page(len,start,side,16);
   U old=reqs;
   refuse=1;attempt=i+1;
   page(len,start,side,16);
   T(reqs,old);T(refused,attempt);
   attempt=0;
   page(len,start,side,16);
   T(reqs,old+1);
   T(livebuf,0);T(live,0);T(closed,lookups);T(frees,allocations);
   if(bad)break;
 }
 say("RETRY denied=");hex(refused);say(" served=");hex(pages);
 say(" failures=");hex(bad);say(" checks=");hex(checks);say(" requests=");hex(reqs);
 say(" replies=");hex(replies);say(" rows=");hex(remote_rows);say(" alloc=");hex(allocations);
 say(" freed=");hex(frees);say(" peak=");hex(peakbuf);say(" queries=");hex(lookups);
 say(" closed=");hex(closed);say(" warnings=");hex(warnings);
 say(" normal=");hex(returns[0]);say(" paired=");hex(returns[1]);say("\\n");
 return bad!=0;
}
"""
c=base/(name+'.c')
c.write_text(source)
elf=base/(name+'.elf')
r=sp.run([tc/'sh-elf-gcc.exe','-ml','-m4-single-only','-Wa,--isa=sh4','-O2','-g','-ffreestanding','-fno-builtin','-fno-leading-underscore','-I',lab,'-Wall','-Wextra','-Werror','-nostdlib','-Wl,-T,'+str(tests/'core_sim.ld'),'-o',elf,tests/'core_start.S',c,'-lgcc'],capture_output=True,env=env)
(base/(name+'.compile')).write_bytes(r.stdout+r.stderr)
assert r.returncode==0,r.stderr[:1600]
gdb=base/(name+'.gdb')
gdb.write_text('\n'.join(['set pagination off','set confirm off','set endian little','set architecture sh4','target sim 28','load','break *0x02000000','run','restore '+raw.as_posix()+' binary 0x08000000','delete breakpoints','continue','if $_isvoid($_exitcode)','info registers','x/8i $pc','end'])+'\n')
r=sp.run([tc/'sh-elf-gdb.exe','-batch','-x',gdb,elf],capture_output=True,env=env,timeout=140)
log=(r.stdout+r.stderr).decode(errors='replace')
(base/(name+'.log')).write_text(log)
print(log[-1400:])
stats={k:int(v,16) for k,v in re.findall(r'(\w+)=0x([0-9a-f]{8})',log.split("RETRY ")[-1])}
assert 'exited normally' in log and r.returncode==0 and 'warning 0x' not in log and 'failed ' not in log
assert stats['alloc']==stats['freed'] and stats['queries']==stats['closed']
assert stats['failures']==0 and stats['denied']==n and stats['served']==2*n
assert stats['requests']==2*n and stats['replies']==stats['rows']+4*n
result={'raw':sha(raw),'hardware':False,'fixture':{f.name:sha(f) for f in [Path(__file__),lab/'link303.c',lab/'route303.c',tests/'core_start.S',tests/'core_sim.ld',c,base/(name+'.log')]},'stats':stats,'passed':True}
(base/(name+'.json')).write_text(json.dumps(result,indent=2))
print(stats)
